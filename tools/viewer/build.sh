#!/bin/sh
# Build the viewer page from mesh exports of the 3D Builds design.
#   tools/viewer/build.sh CLI DESIGN VERSION
# CLI is the 3D Builds command (artifact-type/cli.mjs), DESIGN the folder of
# design files (model/source, or the design's project folder), VERSION its
# version id. Run from anywhere. Writes tools/viewer/out/site/.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cli=$1 design=$2 version=$3
out="$here/out"
mkdir -p "$out/poses" "$out/site"
work=$(mktemp -d)
cp "$design"/*.txt "$design"/*.json "$work"/
angle=0
while [ "$angle" -lt 720 ]; do
  node "$cli" "$work" --built "$out/poses/p$angle.json" --pose "crank_train.spin=${angle}deg" --manifest old >"$work/log" 2>&1 ||
    { cat "$work/log" >&2; exit 1; }
  angle=$((angle + 10))
done
rm -rf "$work"
python3 "$here/export.py" --poses "$out/poses" --design "$design" --out "$out/site/data.json" --version "$version"
cp "$here"/page/* "$out/site/"
echo "site written to $out/site"
