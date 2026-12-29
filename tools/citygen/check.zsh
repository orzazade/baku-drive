#!/bin/zsh -f
# Builds the tool, makes the city in target/city and runs its checks. Prints CITY OK and exits 0 when all is well.
set -eu
here=${0:A:h}; root=${here:h:h}
# SUMS throws each tile away once it is counted: never in the folder the game is made from.
[[ -n ${SUMS:-} && ${OUT:-city} == city ]] && { print "FAIL SUMS=1 needs OUT=<name>, or it empties target/city"; exit 1 }
source $root/tools/room.zsh
cargo build --release --quiet --manifest-path $here/Cargo.toml
marks=$root/art/astra/target/landmarks.json
# A new list of the Old City may take the tower over.
[[ -f $marks && ! $root/art/oldcity/places.json -nt $marks ]] || (cd $root/art/astra && python3 placement.py)
more=($root/mapdata/heroes/*things.json(N) $root/mapdata/heroes/*-floors.json(N) $root/art/astra/target/skyline.json(N) $root/art/astra/target/east.json(N) $root/art/places/places.json(N) $root/art/seafront/seafront.json(N) $root/art/oldcity/places.json(N) $root/art/westtown/places.json(N) $root/art/north/places.json(N) $root/art/modern/places.json(N) $root/art/heritage/places.json(N) $root/art/southsea/places.json(N) $root/art/westside/places.json(N) $root/art/eastside/places.json(N) $root/art/landmarks2/places.json(N) $root/art/newer/places.json(N) $root/art/westtown/things.json(N) $root/art/north/things.json(N) $root/art/modern/things.json(N) $root/art/southsea/things.json(N) $root/art/westside/things.json(N) $root/art/eastside/things.json(N) $root/mapdata/squares/things.json $root/mapdata/squares/oldwall.json $root/art/cars/cars.json(N) $root/mapdata/source/mapillary-things-*.json.gz(N) $root/mapdata/streets.json $root/mapdata/bigroads.json $root/mapdata/source/osm-more-2026-12-24.json.gz $root/mapdata/source/osm-more-southwest-2026-12-24.json.gz $root/mapdata/source/osm-more-east-2026-12-24.json.gz $root/mapdata/source/houses-more-2026-12-24.json.gz $root/mapdata/source/houses-more-southwest-2026-12-24.json.gz $root/mapdata/source/houses-more-east-2026-12-24.json.gz $root/mapdata/source/osm-more-airport-2026-12-25.json.gz $root/mapdata/source/houses-more-airport-2026-12-25.json.gz $root/mapdata/source/srtm-30m-n40e050.tif $root/art/fronts $root/mapdata/fronts $root/mapdata/roads $root/mapdata/roads/lamps.json $root/mapdata/source/trees-*.bin.gz $root/mapdata/source/green-*.bin.gz $root/art/spans)
# No `exec` here: it would give the turn away (`room.zsh`) while the work goes on.
start=$(mktemp) end=0
# What the road check read last time: if the map maker writes no new one, there is none.
rm -f $root/target/${OUT:-city}/roadside.bin
$here/target/release/citygen $root/mapdata/source/osm-central-baku-2026-12-23.json.gz $root/mapdata/source/srtm-30m-n40e049.tif $root/target/${OUT:-city} $root/mapdata/source/houses-extra-2026-12-23.json.gz $marks $more || end=$?
# A car drives every lane of what was made: what stands in its way, where the road breaks. roads-limits.json says how many places of each fault may be left.
# Also after a FAIL above, but not on an older city when the map maker did not get to its end.
if [[ $root/target/${OUT:-city}/city.json -nt $start ]]; then $here/target/release/roads $root/target/${OUT:-city} $root/art $here/roads-limits.json || end=$?; fi
# 1.1 GB that only the road check reads; it stays when something was wrong.
(( end )) || rm -f $root/target/${OUT:-city}/roadside.bin
rm -f $start
exit $end
