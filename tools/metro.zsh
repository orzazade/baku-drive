#!/bin/zsh
# The metro on paper: tracks, tunnels, stops and rooms of all lines, checked, in target/metro/metro.json. About ten seconds.
# tools/metro.zsh [repo of the buildings] [folder of the city]
set -e
cd ${0:A:h}/..
main=${$(git rev-parse --path-format=absolute --git-common-dir):h}
# The copy of tools/metro-models.zsh, for its lists belong to the shapes that were built.
buildings=${1:-$PWD/target/metro/src}; [[ -d $buildings/metro-list && -d $buildings/underpass ]] || buildings=${main:h:h}/baku-buildings
# The shapes of the stations are those of the copy, but where doors and passages lie in the city changes without them: that comes from where the map has it. On 28 Dec 2026 a list seven hours old put the gates of
# Memar Əcəmi-2 where no passage led any more.
if [[ $buildings == $PWD/target/metro/src ]]; then
  for f in metro-list/stations.json metro-list/underpasses.json underpass/places.json underpass/pieces.json; do cp ${main:h:h}/baku-buildings/$f $buildings/$f; done
fi
cmp -s $buildings/underpass/places.json art/spans/UnderpassPlaces.json || { print "FAIL the passages of $buildings are not those of the map (art/spans/UnderpassPlaces.json): tools/heroes.zsh first"; exit 1 }
city=${2:-target/city}
[[ -f $city/ground.bin ]] || city=$main/target/city
cargo test -q --release --manifest-path tools/citygen/Cargo.toml --bin metro
cargo build -q --release --manifest-path tools/citygen/Cargo.toml --bin metro
tools/citygen/target/release/metro $buildings $city mapdata/source target/metro
