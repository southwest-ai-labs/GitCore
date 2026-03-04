#!/usr/bin/env bash
set -euo pipefail

checks=(
  ".gitcore/ARCHITECTURE.md"
  ".gitcore/AGENT_INDEX.md"
  ".gitcore/features.json"
  ".gitcore/planning/PLANNING.md"
  ".gitcore/planning/TASK.md"
  "AGENTS.md"
  ".github/copilot-instructions.md"
)

failed=0

echo "Running protocol doctor checks..."
for path in "${checks[@]}"; do
  if [[ -f "$path" ]]; then
    echo "[OK] $path"
  else
    echo "[MISSING] $path"
    failed=1
  fi
done

if [[ -f ".gitcore/features.json" ]]; then
  if ! jq . ".gitcore/features.json" >/dev/null 2>&1; then
    echo "[ERROR] .gitcore/features.json is invalid JSON"
    failed=1
  else
    echo "[OK] .gitcore/features.json is valid JSON"
  fi
fi

if [[ "$failed" -ne 0 ]]; then
  echo "Protocol doctor found issues."
  exit 1
fi

echo "Protocol doctor passed."

