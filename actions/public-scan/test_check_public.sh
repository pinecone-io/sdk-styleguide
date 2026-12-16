#!/usr/bin/env bash
# Tests for check_public.sh. Each case scans a throwaway git repo from this
# folder's copy of the script, as the action does, so the result doesn't depend
# on this repo's own content.
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
failures=0

# A fresh repo holding one committed file, by an author whose name holds regex
# metacharacters.
make_repo() {
  local repo=$1
  mkdir -p "$repo"
  printf 'The client retries a failed request.\n' > "$repo/notes.md"
  git -C "$repo" init -q
  git -C "$repo" add -A
  git -C "$repo" -c user.name='Pat (QA) Example' -c user.email=pat@example.com \
    -c commit.gpgsign=false -c core.hooksPath=/dev/null commit -q -m init
}

# expect <name> <exit: 0 or nonzero> <text the output must contain> <deny-list lines, NONE or MISSING> <scan args>...
expect() {
  local name=$1 want_exit=$2 want_text=$3 deny=$4 out rc ok=1
  shift 4
  if [ "$deny" = NONE ]; then
    out=$(env -u PUBLIC_SCAN_DENYLIST "$here/check_public.sh" "$@" 2>&1)
  elif [ "$deny" = MISSING ]; then
    out=$(PUBLIC_SCAN_DENYLIST="$tmp/no-such-file" "$here/check_public.sh" "$@" 2>&1)
  else
    printf '%s\n' "$deny" > "$tmp/deny"
    out=$(PUBLIC_SCAN_DENYLIST="$tmp/deny" "$here/check_public.sh" "$@" 2>&1)
  fi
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
expect "a clean tree passes" 0 "ok: no deny-listed names (1 patterns)" 'zzqq-absent' "$tmp/clean"
expect "the scan reads the given checkout, not its own" 0 "scanning 1 files in" 'zzqq-absent' "$tmp/clean"
expect "an invalid deny-list regex fails the scan" nonzero "grep exited 2" 'unbalanced(' "$tmp/clean"
expect "one invalid pattern among valid ones fails the scan" nonzero "grep exited 2" $'zzqq-absent\n[unclosed' "$tmp/clean"
expect "a deny-listed name fails the scan" nonzero "notes.md:1:" 'retr(y|ies)' "$tmp/clean"
expect "no deny list skips that check" 0 "skipped: deny-list check (no deny list given)" NONE "$tmp/clean"
expect "a deny list of comments and blank lines skips that check" 0 "skipped: deny-list check (the deny list holds no patterns)" $'# a comment\n\n' "$tmp/clean"
expect "a deny list that names a missing file fails the scan" nonzero "names no readable file" MISSING "$tmp/clean"
expect "a directory outside any checkout fails the scan" nonzero "is not a git checkout" NONE "$tmp"

make_repo "$tmp/named"
printf 'Reviewed by Pat (QA) Example.\n' >> "$tmp/named/notes.md"
expect "a committer name with regex metacharacters is found" nonzero "FAIL committer names" 'zzqq-absent' "$tmp/named"

make_repo "$tmp/held"
mkdir -p "$tmp/held/docs" "$tmp/held/src"
printf 'See github.com/example/repo/%s/12.\n' pull > "$tmp/held/docs/history.md"
printf 'See github.com/example/repo/%s/34.\n' issues > "$tmp/held/src/main.py"
expect "an untracked file is scanned" nonzero "docs/history.md:1:" NONE "$tmp/held"
expect "an excluded path is not scanned" nonzero "src/main.py:1:" NONE --exclude 'docs/*.md' "$tmp/held"
out=$("$here/check_public.sh" --exclude 'docs/*.md' "$tmp/held" 2>&1)
if grep -qF "docs/history.md:" <<< "$out"; then
  echo "FAIL an excluded path is not scanned: docs/history.md was reported:"
  sed 's/^/  /' <<< "$out"
  failures=$((failures + 1))
fi
expect "every excluded path is skipped" 0 "excluded: src/main.py" NONE --exclude 'docs/*.md' --exclude src/main.py "$tmp/held"
expect "excluding every file fails the scan" nonzero "no files to scan" NONE --exclude '*' "$tmp/held"

# One synthetic example per built-in category. Each fixture line and label is
# split with %s or "" so this file holds no match for the scan it tests.
category() {
  local name=$1 label=$2 format=$3 piece=$4 repo
  repo=$(mktemp -d "$tmp/category.XXXXXX")
  make_repo "$repo"
  printf "$format\n" "$piece" > "$repo/links.md"
  expect "$name fails the scan" nonzero "FAIL $label" 'zzqq-absent' "$repo"
}
category "a repo named *-internal" "links to repos named *-internal" 'See github.com/example/widgets%s.' -internal
category "a vault reference" "1Pass""word references" 'token: op:%s/example-vault/example-item/field' /
category "a workspace page link" "No""tion references" 'See https://www.notion%s/example-workspace/Example-Page-0123' .so
category "a chat link" "Slack or Google Docs links" 'See https://example-team.slack%s/archives/C0000000000' .com
category "a document link" "Slack or Google Docs links" 'See https://docs.google%s/document/d/EXAMPLE0000/edit' .com
category "an owner and a repo named *-internal" "links to repos named *-internal" 'Mirrors example-org/python-sdk%s.' -internal
category "an SSH remote to a repo named *-internal" "links to repos named *-internal" 'git@github.com:acme/widget%s.git' -internal

# Hyphenated words and package names that end in -internal pass.
plain() {
  local name=$1 file=$2 format=$3 piece=$4 repo
  repo=$(mktemp -d "$tmp/plain.XXXXXX")
  make_repo "$repo"
  mkdir -p "$(dirname "$repo/$file")"
  printf "$format\n" "$piece" > "$repo/$file"
  expect "$name passes the scan" 0 "ok: no links to repos named *-internal" NONE "$repo"
}
plain "a crate in a lock file" Cargo.lock 'name = "pin-project%s"' -internal
plain "a hyphenated comment" src/client.py '# An SDK%s helper.' -internal
plain "a hyphenated test comment" tests/test_paths.py '# Covers non%s paths.' -internal

# commit_as <repo> <name> <email>: add a commit by that author.
commit_as() {
  printf '%s\n' "$2" >> "$1/authors.txt"
  git -C "$1" add -A
  git -C "$1" -c user.name="$2" -c user.email="$3" \
    -c commit.gpgsign=false -c core.hooksPath=/dev/null commit -q -m "change by $2"
}

# Automation authors named in the tree pass; a person named there fails.
make_repo "$tmp/automation"
commit_as "$tmp/automation" "Example ""CI" ci@example.com
commit_as "$tmp/automation" "Release Robot" "no""reply@example.com"
commit_as "$tmp/automation" "Docs Builder" docs@example.com
commit_as "$tmp/automation" "Example Release[bot]" release@example.com
printf '# Built by %s, Release Robot, Docs Builder and Example Release[bot].\n' "Example ""CI" > "$tmp/automation/build.py"
expect "automation author names in the tree pass" 0 "ok: no committer names" NONE --allow-name "Docs Builder" "$tmp/automation"
expect "an author not allowed by name still fails" nonzero "build.py:1:" NONE "$tmp/automation"
commit_as "$tmp/automation" "Sam Example" "12345+sam@users.no""reply.github.com"
printf 'Reviewed by Sam Example.\n' >> "$tmp/automation/notes.md"
expect "a person with a personal noreply address fails" nonzero "notes.md:2:" NONE --allow-name "Docs Builder" "$tmp/automation"

[ "$failures" -eq 0 ] && echo "all public-scan tests passed"
exit $((failures > 0))
