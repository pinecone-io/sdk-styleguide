#!/usr/bin/env bash
# Lint a pull request description with this tree's SDKProse and SDKPullRequest
# styles, through vale/pr-description.ini, laid out as a consuming repo would.
# A PR that changes a rule is judged by the rule it proposes.
#
#   scripts/lint_pr_description.sh pr-body.md
#
# Warnings print; only errors fail. First proves the rules still catch a known
# wall of text, since a config that loads no rules would pass everything.
set -uo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
body=${1:?usage: lint_pr_description.sh <description file>}
[ -f "$body" ] || { echo "no such file: $body" >&2; exit 2; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/.vale"
cp -R "$root/styles" "$tmp/.vale/styles"
cp "$root/vale/pr-description.ini" "$tmp/.vale/pr-description.ini"
config="$tmp/.vale/pr-description.ini"

canary="$root/fixtures/SDKPullRequest/bad-walls.md"
rc=0
vale --config "$config" --minAlertLevel=error "$canary" > /dev/null || rc=$?
if [ "$rc" -ne 1 ]; then
  echo "::error::Vale exited $rc on $(basename "$canary"); expected 1 (errors found). The PR rules are not loading."
  exit 1
fi

# Vale names the file it lints; give it a name the reader recognizes.
tr -d '\r' < "$body" > "$tmp/pr-description.md"
rc=0
( cd "$tmp" && vale --config "$config" --minAlertLevel=warning pr-description.md ) || rc=$?
if [ "$rc" -ne 0 ]; then
  echo "::error::The PR description failed the prose check. Line numbers count from the top of the description. Fix each error, then edit the description; the check reruns on edit."
fi
exit "$rc"
