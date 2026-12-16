#!/usr/bin/env bash
# Scan every tracked and untracked file of a git checkout for content that must
# not appear in a public repo.
#   check_public.sh [--exclude PATHSPEC]... [DIR]
# DIR defaults to the checkout holding the current directory. Each --exclude is
# a git pathspec, such as docs/*.md, naming files the scan skips. Names the repo
# can't list go in a deny list outside it, one extended regex per line, passed
# as PUBLIC_SCAN_DENYLIST. Committer names match as fixed strings.
set -uo pipefail
dir=.
excludes=()
while [ $# -gt 0 ]; do
  case $1 in
    --exclude)
      if [ $# -lt 2 ] || [ -z "$2" ]; then echo "--exclude needs a pathspec" >&2; exit 2; fi
      excludes+=(":(exclude)$2"); shift 2 ;;
    --) dir=${2:-.}; break ;;
    -*) echo "unknown argument: $1" >&2; exit 2 ;;
    *) dir=$1; shift ;;
  esac
done

if ! root=$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null); then
  echo "FAIL: $dir is not a git checkout; check out the repository first"
  exit 1
fi
root=$(cd "$root" && pwd -P)
self="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)/$(basename "${BASH_SOURCE[0]}")"
self=${self#"$root"/}
status=0

files=()
while IFS= read -r -d '' f; do
  [ "$f" = "$self" ] || [ ! -f "$root/$f" ] || files+=("$f")
done < <(git -C "$root" ls-files -z --cached --others --exclude-standard -- ${excludes[@]+"${excludes[@]}"})
if [ ${#files[@]} -eq 0 ]; then
  echo "FAIL: no files to scan in $root"
  exit 1
fi
echo "scanning ${#files[@]} files in $root"
for e in ${excludes[@]+"${excludes[@]}"}; do echo "excluded: ${e#:(exclude)}"; done

# Patterns may hold several lines; grep treats each line as its own pattern.
# grep exits 0 on a match, 1 on none, and 2 on an error such as an invalid
# regex. An error fails the scan, since it proves nothing about the tree.
scan() {
  local label=$1 pattern=$2 flags=${3:--E}
  local hits errfile err rc
  errfile=$(mktemp)
  hits=$(cd "$root" && grep -H -n -I "$flags" -e "$pattern" -- "${files[@]}" 2>"$errfile")
  rc=$?
  err=$(cat "$errfile")
  rm -f "$errfile"
  if [ "$rc" -gt 1 ] || [ -n "$err" ]; then
    echo "FAIL $label: grep exited $rc, so this check did not run:"
    sed 's/^/  /' <<< "${err:-no error message}"
    status=1
  elif [ -n "$hits" ]; then
    echo "FAIL $label:"
    sed 's/^/  /' <<< "$hits"
    status=1
  else
    echo "ok: no $label"
  fi
}

scan "links to repos named *-internal" '[A-Za-z0-9_.]-internal([^A-Za-z0-9_]|$)' -iE
scan "PR or issue links" 'github\.com/[^/ ]+/[^/ ]+/(pull|issues)/[0-9]+'
scan "1Password references" '1password|op://' -iE
scan "Notion references" 'notion\.(so|site)|\bNotion\b'
scan "Slack or Google Docs links" '[a-z0-9-]+\.slack\.com/|docs\.google\.com/' -iE

if [ "$(git -C "$root" rev-parse --is-shallow-repository)" = true ]; then
  echo "note: shallow clone, so committer names come only from the fetched commits; fetch full history to check them all"
fi
names=$(git -C "$root" log --format='%an' 2>/dev/null | sort -u | grep ' ' || true)
if [ -n "$names" ]; then
  scan "committer names" "$names" -iF
else
  echo "skipped: committer names (no history with full names)"
fi

if [ -z "${PUBLIC_SCAN_DENYLIST:-}" ]; then
  echo "skipped: deny-list check (no deny list given)"
elif [ ! -f "$PUBLIC_SCAN_DENYLIST" ] || [ ! -r "$PUBLIC_SCAN_DENYLIST" ]; then
  echo "FAIL deny list: PUBLIC_SCAN_DENYLIST names no readable file"
  status=1
else
  denied=$(grep -v -e '^[[:space:]]*$' -e '^#' "$PUBLIC_SCAN_DENYLIST" || true)
  if [ -z "$denied" ]; then
    echo "skipped: deny-list check (the deny list holds no patterns)"
  else
    scan "deny-listed names ($(grep -c '' <<< "$denied") patterns)" "$denied" -iE
  fi
fi

exit $status
