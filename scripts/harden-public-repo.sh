#!/usr/bin/env bash
# harden-public-repo.sh — stop a PUBLIC repo from publishing internal lab state.
#
# GitCore protocol tool. Works with git + the canonical leak gate. No network.
#
#   harden-public-repo.sh [--repo <path>] [--check | --apply]
#
#   --check  (default) Audit only: reports what is published. Changes nothing.
#   --apply            Adds the gitignore fragment and `git rm --cached` the
#                      internal paths. STAGES changes; never commits or pushes.
#
# Exit: 0 clean, 1 findings in --check, 2 usage/config error.
#
# After --apply you must review, commit and push yourself. If the material was
# already public, adding it to .gitignore is NOT enough: the history needs
# purging and any leaked secret needs rotation.
set -uo pipefail

GITCORE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GATE="$GITCORE_DIR/scripts/swal-leak-gate.mjs"
FRAGMENT="$GITCORE_DIR/templates/public-repo.gitignore"

REPO=""
MODE="check"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo) REPO="$2"; shift 2 ;;
    --apply) MODE="apply"; shift ;;
    --check) MODE="check"; shift ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done

REPO="${REPO:-$(git rev-parse --show-toplevel 2>/dev/null)}"
[[ -z "$REPO" || ! -d "$REPO/.git" ]] && { echo "not a git repo; use --repo <path>" >&2; exit 2; }
[[ -f "$GATE" ]] || { echo "canonical gate missing: $GATE" >&2; exit 2; }
[[ -f "$FRAGMENT" ]] || { echo "gitignore fragment missing: $FRAGMENT" >&2; exit 2; }

cd "$REPO"
NAME="$(basename "$REPO")"

echo "═══ harden-public-repo: $NAME ($MODE) ═══"

# Refuse to touch a repo that is not actually public: gitignoring internal
# planning inside the private source of truth would hide legitimate work.
VIS="$(git config swal.repo-visibility 2>/dev/null || true)"
if [[ -z "$VIS" ]] && command -v gh >/dev/null 2>&1; then
  P="$(gh repo view --json isPrivate -q .isPrivate 2>/dev/null || true)"
  [[ "$P" == "true" ]] && VIS="private"
  [[ "$P" == "false" ]] && VIS="public"
fi
VIS="${VIS:-unknown}"
echo "visibility: $VIS"
if [[ "$VIS" != "public" ]]; then
  echo "→ not confirmed public; refusing to modify. Set 'git config swal.repo-visibility public' if it is."
  [[ "$MODE" == "apply" ]] && exit 2
fi

echo
echo "── audit ──"
node "$GATE" --all --json > /tmp/harden-"$NAME".json 2>/dev/null || true

INTERNAL_PATHS=(
  ".gitcore/planning" ".gitcore/chronicles" ".gitcore/waves" ".gitcore/sdd"
  ".gitcore/issues" ".gitcore/features.details" ".gitcore/releases"
  ".gitcore/AGENT_INDEX.md" ".gitcore/ARCHITECTURE.md" ".gitcore/SRC.md"
  ".gitcore/CONTEXT_LOG.md" ".gitcore/STATE.md" ".gitcore/TODO.md"
  ".gitcore/features-status.md" ".gitcore/implementation-score.json"
  ".gitcore/skill-registry.json" ".gitcore/.skill-registry.cache.json"
  ".hermes" ".atl" ".gestalt" ".jules" ".xavier-backups"
  ".xavier" ".skill-registry.cache.json" ".mcp.json"
  "PLANNING.md" "TASK.md" "tasks.json" "HANDOFF.md"
  "docs/plans"
)

# Patterns that may live at any depth (need git :(glob) pathspec).
INTERNAL_GLOBS=(
  ":(glob)**/SESSION_HANDOFF*.md"
  ":(glob)**/HANDOFF*.md"
  ":(glob)**/body-*.md"
  ":(glob)**/PLANNING.md"
  ":(glob)**/TASK.md"
  ":(glob)**/tasks.json"
)

# Build/runtime artifacts that are usually already gitignored but were
# tracked before the rule existed. Ignoring a tracked path does NOT untrack it.
ARTIFACT_PATHS=("target" "__pycache__" ".pytest_cache" "node_modules/.cache"
                "dist" "build" "coverage" ".turbo" "*.profraw")

TRACKED=()
for p in "${INTERNAL_PATHS[@]}" "${ARTIFACT_PATHS[@]}"; do
  if [[ -n "$(git ls-files -- "$p" 2>/dev/null)" ]]; then
    n="$(git ls-files -- "$p" | wc -l)"
    TRACKED+=("$p")
    echo "  ✖ TRACKED ($n files): $p"
  fi
done
for p in "${INTERNAL_GLOBS[@]}"; do
  files="$(git ls-files -- "$p" 2>/dev/null)"
  if [[ -n "$files" ]]; then
    n="$(printf '%s\n' "$files" | wc -l)"
    TRACKED+=("$p")
    echo "  ✖ TRACKED ($n files): $p"
  fi
done

if [[ ${#TRACKED[@]} -eq 0 ]]; then
  echo "  ✔ no internal lab state tracked in this repo"
else
  echo
  echo "  ${#TRACKED[@]} internal path(s) published in a PUBLIC repo."
fi

if [[ "$MODE" == "check" ]]; then
  echo
  echo "── next ──"
  [[ ${#TRACKED[@]} -gt 0 ]] && echo "  re-run with --apply to untrack them (stages changes, no commit)"
  echo "  full findings: /tmp/harden-$NAME.json"
  [[ ${#TRACKED[@]} -gt 0 ]] && exit 1
  exit 0
fi

# ── apply ──
echo
echo "── applying ──"

# 1. gitignore fragment (marker-delimited, refreshed on every run so the
#    rule set never goes stale in a repo that was hardened earlier).
MARK_BEGIN="# >>> GITCORE PUBLIC REPO HARDENING >>>"
MARK_END="# <<< GITCORE PUBLIC REPO HARDENING <<<"

strip_block() {
  [ -f .gitignore ] || return 0
  awk -v b="$MARK_BEGIN" -v e="$MARK_END" '
    $0 == b { skip=1; next }
    $0 == e { skip=0; next }
    !skip { print }
  ' .gitignore > .gitignore.tmp && mv .gitignore.tmp .gitignore
  # drop trailing blank lines left behind
  awk 'BEGIN{RS="";FS="\n"} {print}' .gitignore > .gitignore.tmp 2>/dev/null && mv .gitignore.tmp .gitignore
}

if grep -qF "$MARK_BEGIN" .gitignore 2>/dev/null; then
  strip_block
  echo "  • refreshed existing gitignore fragment"
fi
{
  echo ""
  echo "$MARK_BEGIN"
  cat "$FRAGMENT"
  echo "$MARK_END"
} >> .gitignore
git add .gitignore
echo "  ✓ gitignore fragment applied (staged)"

# 2. untrack (index only; files stay on disk)
if [[ ${#TRACKED[@]} -gt 0 ]]; then
  git rm -r --cached --quiet -- "${TRACKED[@]}" 2>/dev/null && \
    echo "  ✓ untracked ${#TRACKED[@]} internal path(s)" || \
    echo "  ✖ git rm --cached failed; resolve manually"
fi

echo
echo "── done. Review, then commit and push. ──"
echo "  If any of this was already public: purge history and ROTATE any exposed secret."
exit 0
