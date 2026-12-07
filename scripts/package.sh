#!/usr/bin/env bash
# Build the Vale package: dist/SDKStyleguide.zip, holding SDKStyleguide/styles/<Style>/.
# The release workflow runs this; so does scripts/verify.sh.
set -euo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
out="${1:-$root/dist}"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/SDKStyleguide" "$out"
cp -R "$root/styles" "$stage/SDKStyleguide/styles"
rm -f "$out/SDKStyleguide.zip"
# Fixed timestamps and sorted entries, so the same tree always builds the same zip.
find "$stage/SDKStyleguide" -exec touch -t 202001010000 {} +
( cd "$stage" && find SDKStyleguide -print | LC_ALL=C sort | zip -q -X -D "$out/SDKStyleguide.zip" -@ )
echo "$out/SDKStyleguide.zip"
