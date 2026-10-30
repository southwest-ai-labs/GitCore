#!/usr/bin/env bash
# Regression test for swal-leak-gate.mjs content scope: public content rules
# only judge ADDED lines (staged/push), secrets always scan the whole file,
# --all scans everything. Builds throwaway repos under a temp dir (plumbing
# commits, no hooks involved) and never touches the caller's repository.
set -euo pipefail
GATE="$(cd "$(dirname "$0")" && pwd)/swal-leak-gate.mjs"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
cd "$T"; git init -q --bare origin.git; git init -q -b main w; cd w
TOK="ghp_$(head -c 400 /dev/urandom | tr -dc 'A-Za-z0-9' | head -c 36)"
mkdir -p .gitcore src; echo '{"visibility":"public"}' > .gitcore/leak-policy.json
printf '\n\nfn a() {}\nlet burn_rate = 1;\nfn b() {}\n' > src/gov.rs
printf 'const K = "%s";\nfn c() {}\n' "$TOK" > src/old_secret.rs
mc() { git add -A; local t; t=$(git write-tree)
  if [ -n "${1:-}" ]; then echo m | git -c user.name=t -c user.email=t@t commit-tree "$t" -p "$1"
  else echo m | git -c user.name=t -c user.email=t@t commit-tree "$t"; fi; }
viol() { node "$GATE" "$@" --json | python3 -c 'import json,sys;d=json.load(sys.stdin);print(" ".join(sorted(f"{v["file"]}:{v["line"]}:{v["severity"]}" for v in d["violations"])))' || true; }
fail=0
check() { local name=$1 want=$2 got=$3; if [ "$got" = "$want" ]; then echo "ok   $name"; else echo "FAIL $name: want [$want] got [$got]"; fail=1; fi; }
B=$(mc); git update-ref refs/heads/main "$B"; git reset -q --hard main
git remote add origin "$T/origin.git"; git update-ref refs/remotes/origin/main "$B"; git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/main

sed -i 's/fn b() {}/fn b() { 1 }/' src/gov.rs; git add -A
check "staged: pre-existing public term in touched file passes" "" "$(viol --staged)"
echo 'let burn rate x;' >> src/gov.rs; git add -A
check "staged: added public term blocks" "src/gov.rs:6:STRICT_PUBLIC" "$(viol --staged)"
git reset -q --hard; echo 'fn d() {}' >> src/old_secret.rs; git add -A
check "staged: pre-existing secret in touched file still blocks" "src/old_secret.rs:1:CRITICAL" "$(viol --staged)"
git reset -q --hard
git mv src/gov.rs src/gov2.rs; sed -i 's/fn b() {}/fn b() { 3 }/' src/gov2.rs; git add -A
check "staged: renamed file with pre-existing term passes" "" "$(viol --staged)"
git reset -q --hard; rm -f src/gov2.rs
printf 'src/gov3.rs -diff\n' > .gitattributes; git add -A; B2=$(mc "$B"); git update-ref refs/heads/main "$B2"; git reset -q --hard main
git mv src/gov.rs src/gov3.rs; echo 'let burn rate y;' >> src/gov3.rs; git add -A
check "staged: modified rename shown as binary scans whole file" "src/gov3.rs:4:STRICT_PUBLIC src/gov3.rs:6:STRICT_PUBLIC" "$(viol --staged)"
git reset -q --hard; rm -f src/gov3.rs; git update-ref refs/heads/main "$B"; git reset -q --hard main
sed -i -e 's/fn a() {}/fn a() { 4 }/' -e 's/fn b() {}/fn b() { 4 }/' src/gov.rs; git add -A
check "staged: unchanged line between edits passes (interHunkContext)" "" "$(git config diff.interHunkContext 10; viol --staged; git config --unset diff.interHunkContext)"
git reset -q --hard; chmod +x src/gov.rs; git add -A
check "staged: mode-only change passes" "" "$(viol --staged)"
git reset -q --hard; chmod -x src/gov.rs
cp src/gov.rs "src/my gov.rs"; git add -A; B3=$(mc "$B"); git update-ref refs/heads/main "$B3"; git reset -q --hard main
sed -i 's/fn b() {}/fn b() { 5 }/' "src/my gov.rs"; git add -A
check "staged: path with space, unrelated edit passes" "" "$(viol --staged)"
git reset -q --hard; git update-ref refs/heads/main "$B"; git reset -q --hard main
sed -i '/fn a() {}/d' src/gov.rs; git add -A
check "staged: deletion-only change passes" "" "$(viol --staged)"
git reset -q --hard

git checkout -q -b feat
sed -i 's/fn a() {}/fn a() { 2 }/' src/gov.rs; C1=$(mc "$B"); git update-ref refs/heads/feat "$C1"; git reset -q --hard feat
check "push: pre-existing public term passes" "" "$(viol --push)"
echo 'const N: &str = "burn rate";' >> src/gov.rs; C2=$(mc "$C1"); git update-ref refs/heads/feat "$C2"; git reset -q --hard feat
check "push: added public term blocks" "src/gov.rs:6:STRICT_PUBLIC" "$(viol --push)"
check "all: every line scanned" "src/gov.rs:4:STRICT_PUBLIC src/gov.rs:6:STRICT_PUBLIC src/old_secret.rs:1:CRITICAL" "$(viol --all)"
exit $fail
