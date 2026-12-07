#!/usr/bin/env bash
# Scan every file in the tree for content that must not appear in a public repo.
#
# Built-in checks: links into private repos (names ending in -internal), PR and
# issue links, private workspace links (1Password, Notion, Slack, Google Docs),
# and the full names of everyone who has committed here.
#
# Names this repo can't list without publishing them (private repos, internal
# tools, people) go in a deny list kept outside the repo: one extended regex per
# line, matched case-insensitively. Pass its path in PUBLIC_SCAN_DENYLIST. In CI
# it comes from the PUBLIC_SCAN_DENYLIST secret. Without it, that check is
# reported as skipped.
set -uo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
self="scripts/check_public.sh"
status=0

files=()
while IFS= read -r -d '' f; do
  [ "$f" = "$self" ] || [ ! -f "$root/$f" ] || files+=("$f")
done < <(git -C "$root" ls-files -z --cached --others --exclude-standard)

scan() {
  local label=$1 pattern=$2 flags=${3:--E}
  local hits
  hits=$(cd "$root" && grep -n -I "$flags" -e "$pattern" -- "${files[@]}" 2>/dev/null)
  if [ -n "$hits" ]; then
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

names=$(git -C "$root" log --format='%an' 2>/dev/null | sort -u | grep ' ' || true)
if [ -n "$names" ]; then
  scan "committer names" "$(paste -sd'|' - <<< "$names")" -iE
else
  echo "skipped: committer names (no history with full names)"
fi

if [ -n "${PUBLIC_SCAN_DENYLIST:-}" ] && [ -s "$PUBLIC_SCAN_DENYLIST" ]; then
  denied=$(grep -v -e '^[[:space:]]*$' -e '^#' "$PUBLIC_SCAN_DENYLIST" | paste -sd'|' -)
  scan "deny-listed names ($(grep -c -v -e '^[[:space:]]*$' -e '^#' "$PUBLIC_SCAN_DENYLIST") patterns)" "$denied" -iE
else
  echo "skipped: deny list (set PUBLIC_SCAN_DENYLIST to a file of patterns)"
fi

exit $status
