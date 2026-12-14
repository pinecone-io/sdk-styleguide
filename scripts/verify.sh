#!/usr/bin/env bash
# Run every check this repo has, cheapest first. CI runs this same script.
#   1. Vale is the version CI pins, and every workflow pins the same one.
#   2. Fixtures: every rule fires on a bad fixture, good fixtures stay clean,
#      run through each vale/*.ini from a clean consumer layout.
#   3. Package: the release zip builds, and each ini syncs from it and from a
#      commit archive.
#   4. This repo's own docs pass the docs surface.
#   5. The PR format check's own tests, and this repo's PR template.
#   6. Public content: the scan's own tests pass, then nothing private is
#      in the tree.
# Pass --tag vX.Y.Z (the release workflow does) to require the ini files to
# point at that release.
#
# Pass --pr-body FILE, and optionally --pr-title TITLE, to run only the two
# pull request checks on a description you are about to post:
#   scripts/verify.sh --pr-body pr-body.md --pr-title "docs: fix a typo"
set -uo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tag_args=()
pr_body=""
pr_title=()
while [ $# -gt 0 ]; do
  case $1 in
    --tag) tag_args=(--tag "$2"); shift 2 ;;
    --pr-body) pr_body=$2; shift 2 ;;
    --pr-title) pr_title=(--title "$2"); shift 2 ;;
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
  pins=$(sed -nE 's/^ *VALE_(VERSION|SHA256): "(.*)"$/\1 \2/p' "$root"/.github/workflows/*.yml | sort -u)
  if [ "$(grep -c '^VERSION' <<< "$pins")" -ne 1 ] || [ "$(grep -c '^SHA256' <<< "$pins")" -ne 1 ]; then
    echo "the workflows pin different Vale versions or checksums:"
    grep -HE 'VALE_(VERSION|SHA256):' "$root"/.github/workflows/*.yml
    return 1
  fi
  echo "pinned $pinned, installed ${installed:-none}"
  [ -n "$pinned" ] && [ "$pinned" = "$installed" ]
}

lint_own_docs() {
  local tmp rc
  tmp=$(mktemp -d)
  mkdir -p "$tmp/.vale"
  cp -R "$root/styles" "$tmp/.vale/styles"
  cp "$root/vale/docs.ini" "$tmp/.vale/docs.ini"
  vale --config "$tmp/.vale/docs.ini" --minAlertLevel=warning \
    "$root/README.md" "$root/WRITING.md" "$root"/styles/*/README.md
  rc=$?
  rm -rf "$tmp"
  return $rc
}

if [ -n "$pr_body" ]; then
  step "PR title and description" python3 -I "$root/actions/pr-format/check_pr_format.py" ${pr_title[@]+"${pr_title[@]}"} "$pr_body"
  step "Vale $pinned installed" check_vale
  if [ "$pinned" = "$installed" ]; then
    step "PR description prose (Vale)" "$root/scripts/lint_pr_description.sh" "$pr_body"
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
  step "own docs" lint_own_docs
else
  results+=("skip  fixtures, package, own docs (each needs Vale $pinned)")
fi
step "PR format check tests" python3 -I "$root/actions/pr-format/test_check_pr_format.py"
step "PR template" python3 -I "$root/actions/pr-format/check_pr_format.py" --templates="$root/.github/pull_request_template.md"
step "public scan tests" "$root/scripts/test_check_public.sh"
step "public content" "$root/scripts/check_public.sh"

echo
printf '%s\n' "${results[@]}"
exit $status
