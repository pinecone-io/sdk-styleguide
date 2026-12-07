#!/usr/bin/env bash
# Run every check this repo has, cheapest first. CI runs this same script.
#   1. Vale is the version CI pins.
#   2. Fixtures: every rule fires on a bad fixture, good fixtures stay clean,
#      run through each vale/*.ini from a clean consumer layout.
#   3. Package: the release zip builds, and each ini syncs from it.
#   4. This repo's own docs pass the docs surface.
#   5. Public content: nothing private in the tree.
# Pass --tag vX.Y.Z (the release workflow does) to require the ini files to
# point at that release.
set -uo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tag_args=()
[ "${1:-}" = "--tag" ] && tag_args=(--tag "$2")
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

step "Vale $pinned installed" check_vale
if [ "$pinned" = "$installed" ]; then
  step "fixtures" python3 -I "$root/scripts/check_fixtures.py"
  step "package" python3 -I "$root/scripts/check_package.py" ${tag_args[@]+"${tag_args[@]}"}
  step "own docs" lint_own_docs
else
  results+=("skip  fixtures, package, own docs (each needs Vale $pinned)")
fi
step "public content" "$root/scripts/check_public.sh"

echo
printf '%s\n' "${results[@]}"
exit $status
