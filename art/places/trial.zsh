#!/bin/zsh -f
# Only the elevations come from this private city. check.py uses the shared city's streets.
set -eu
cd ${0:A:h}
python3 -B sites.py --trial
kit=$PWD
cd ../..
exec tools/citygen/target/release/citygen mapdata/source/osm-central-baku-2026-12-23.json.gz \
  mapdata/source/srtm-30m-n40e049.tif "$kit/target/city" mapdata/source/houses-extra-2026-12-23.json.gz \
  art/astra/target/landmarks.json art/astra/target/skyline.json "$kit/target/landmarks.json" \
  art/cars/cars.json mapdata/source/mapillary-things-2026-12-24.json.gz mapdata/streets.json art/fronts
