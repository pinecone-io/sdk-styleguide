#!/usr/bin/env bash
# Run every check CI runs, cheapest first, and print a summary.
#   --tag vX.Y.Z   also require the ini files to point at that release.
#   --pr-body FILE [--pr-title TITLE]   run only the two pull request checks.
#   --skip-public-scan   leave the public-content scan to actions/public-scan.
set -uo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tag_args=()
pr_body=""
pr_title=()
public_scan=1
while [ $# -gt 0 ]; do
  case $1 in
    --tag) tag_args=(--tag "$2"); shift 2 ;;
    --pr-body) pr_body=$2; shift 2 ;;
    --pr-title) pr_title=(--title "$2"); shift 2 ;;
    --skip-public-scan) public_scan=0; shift ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
status=0
results=()

step() {
  local name=$1; shift
  echo "== $name"
  if "$@"; then results+=("ok    $name"); else results+=("FAIL  $name"); status=1; fi
}

pinned=$(sed -n 's/^ *VALE_VERSION: "\(.*\)"$/\1/p' "$root/.github/workflows/check.yml")
installed=$(vale --version 2>/dev/null | awk '{print $NF}')
check_vale() {
  local pins
  pins=$(sed -nE 's/^ *VALE_(VERSION|SHA256): "(.*)"$/\1 \2/p' "$root"/.github/workflows/*.yml "$root"/actions/*/action.yml | sort -u)
  if [ "$(grep -c '^VERSION' <<< "$pins")" -ne 1 ] || [ "$(grep -c '^SHA256' <<< "$pins")" -ne 1 ]; then
    echo "the workflows and actions pin different Vale versions or checksums:"
    grep -HE 'VALE_(VERSION|SHA256):' "$root"/.github/workflows/*.yml "$root"/actions/*/action.yml
    return 1
  fi
  echo "pinned $pinned, installed ${installed:-none}"
  [ -n "$pinned" ] && [ "$pinned" = "$installed" ]
}

lint=(python3 -I "$root/actions/prose-lint/lint.py")
lint_own_prose() {
  ( cd "$root" &&
    "${lint[@]}" --surface docs --fail-level warning README.md WRITING.md 'styles/*/README.md' &&
    "${lint[@]}" --surface source --fail-level warning 'scripts/**/*.py' 'actions/**/*.py' )
}

if [ -n "$pr_body" ]; then
  step "PR title and description" python3 -I "$root/actions/pr-format/check_pr_format.py" ${pr_title[@]+"${pr_title[@]}"} "$pr_body"
  step "Vale $pinned installed" check_vale
  if [ "$pinned" = "$installed" ]; then
    step "PR description prose (Vale)" "${lint[@]}" --surface pr-description --event-text pull-request --text-file "$pr_body"
  else
    results+=("skip  PR description prose (needs Vale $pinned)")
  fi
  [ ${#pr_title[@]} -gt 0 ] || results+=("note  title not checked; pass --pr-title")
  echo
  printf '%s\n' "${results[@]}"
  exit $status
fi

step "Vale $pinned installed" check_vale
if [ "$pinned" = "$installed" ]; then
  step "fixtures" python3 -I "$root/scripts/check_fixtures.py"
  step "package" python3 -I "$root/scripts/check_package.py" ${tag_args[@]+"${tag_args[@]}"}
  step "own docs and docstrings" lint_own_prose
else
  results+=("skip  fixtures, package, own docs and docstrings (each needs Vale $pinned)")
fi
step "prose-lint action tests" python3 -I "$root/actions/prose-lint/test_lint.py"
step "PR format check tests" python3 -I "$root/actions/pr-format/test_check_pr_format.py"
step "PR template" python3 -I "$root/actions/pr-format/check_pr_format.py" --templates="$root/.github/pull_request_template.md"
step "public scan tests" "$root/actions/public-scan/test_check_public.sh"
if [ "$public_scan" = 1 ]; then
  step "public content" "$root/actions/public-scan/check_public.sh" "$root"
else
  results+=("skip  public content (run by actions/public-scan)")
fi

echo
printf '%s\n' "${results[@]}"
exit $status
