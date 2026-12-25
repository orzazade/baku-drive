#!/bin/zsh -f
# Checks readings of house fronts:  tools/readings.zsh [mapdata/fronts/read/05.jsonl ...]
# and of streets:                   tools/readings.zsh --roads [mapdata/roads/read/05.jsonl ...]
# and of the second look at walls: tools/readings.zsh --shapes [mapdata/fronts/shapes/01.jsonl ...]
# Without a name it checks all. Ends with READINGS OK.
set -eu
root=${0:A:h:h}
what=check of=fronts
if [[ ${1:-} == --roads ]] { shift; what=checkroads of=roads }
first=$root/mapdata/$of/sheets.jsonl list=$root/mapdata/$of/read
if [[ ${1:-} == --shapes ]] { shift; what=checkshapes first=$root/mapdata/fronts/read list=$root/mapdata/fronts/shapes }
cargo build --release --quiet --manifest-path $root/tools/photocity/Cargo.toml 2>/dev/null || cargo build --release --manifest-path $root/tools/photocity/Cargo.toml
files=($@); (( $#files )) || files=($list/*.jsonl)
exec $root/tools/photocity/target/release/photocity $what $first $files
