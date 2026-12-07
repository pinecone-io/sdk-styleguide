#!/usr/bin/env bash
# Tests for scripts/check_public.sh. Each case runs the scan in a throwaway git
# repo, so the result doesn't depend on this repo's own content.
set -uo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
failures=0

# A fresh repo holding the scan, one committed file, and an author whose name
# holds regex metacharacters.
make_repo() {
  local repo=$1
  mkdir -p "$repo/scripts"
  cp "$root/scripts/check_public.sh" "$repo/scripts/"
  printf 'The client retries a failed request.\n' > "$repo/notes.md"
  git -C "$repo" init -q
  git -C "$repo" add -A
  git -C "$repo" -c user.name='Pat (QA) Example' -c user.email=pat@example.com \
    -c commit.gpgsign=false -c core.hooksPath=/dev/null commit -q -m init
}

# expect <name> <exit: 0 or nonzero> <text the output must contain> <repo> <deny-list lines>
expect() {
  local name=$1 want_exit=$2 want_text=$3 repo=$4 deny=$5 out rc ok=1
  printf '%s\n' "$deny" > "$tmp/deny"
  out=$(PUBLIC_SCAN_DENYLIST="$tmp/deny" "$repo/scripts/check_public.sh" 2>&1)
  rc=$?
  if [ "$want_exit" = 0 ]; then [ "$rc" -eq 0 ] || ok=0; else [ "$rc" -ne 0 ] || ok=0; fi
  grep -qF -- "$want_text" <<< "$out" || ok=0
  if [ "$ok" = 1 ]; then
    echo "ok: $name"
  else
    echo "FAIL $name: exit $rc, wanted $want_exit and output containing '$want_text':"
    sed 's/^/  /' <<< "$out"
    failures=$((failures + 1))
  fi
}

make_repo "$tmp/clean"
expect "a clean tree passes" 0 "ok: no deny-listed names (1 patterns)" "$tmp/clean" 'zzqq-absent'
expect "an invalid deny-list regex fails the scan" nonzero "grep exited 2" "$tmp/clean" 'unbalanced('
expect "one invalid pattern among valid ones fails the scan" nonzero "grep exited 2" "$tmp/clean" $'zzqq-absent\n[unclosed'
expect "a deny-listed name fails the scan" nonzero "notes.md:1:" "$tmp/clean" 'retr(y|ies)'

make_repo "$tmp/named"
printf 'Reviewed by Pat (QA) Example.\n' >> "$tmp/named/notes.md"
expect "a committer name with regex metacharacters is found" nonzero "FAIL committer names" "$tmp/named" 'zzqq-absent'

[ "$failures" -eq 0 ] && echo "all public-scan tests passed"
exit $((failures > 0))
