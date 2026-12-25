#!/bin/zsh -f
# Keep citygen's output separate from the map session. No tool builds here.
set -eu
here=${0:A:h}
repo=${here:h:h}
src=$repo/mapdata/source
input=$here/landmarks.json
out=$here/target/trial
if [[ ${1:-} = buildings ]]; then
    input=$here/target/buildings-landmarks.json
    out=$here/target/buildings
fi
exec $repo/tools/citygen/target/release/citygen $src/osm-central-baku-2026-12-23.json.gz \
    $src/srtm-30m-n40e049.tif $out $src/houses-extra-2026-12-23.json.gz \
    $repo/art/astra/target/landmarks.json $repo/art/astra/target/skyline.json \
    $repo/art/cars/cars.json $src/mapillary-things-2026-12-24.json.gz \
    $repo/mapdata/streets.json $repo/art/fronts $input
