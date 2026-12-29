#!/bin/zsh -f
# Makes the city from the map and loads it into the Unreal project. `tools/unreal-city.zsh '[67]_[5-8]'` does these tiles only (column_row), as a quick test, and leaves
# the game's city alone.
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; log=$root/target/unreal-city.log
source $root/tools/room.zsh
# One load at a time, or one takes the other's half-made city. The lock goes when this script ends, however it ends; Unreal itself may live on after a kill.
mkdir -p $root/target; : >> $root/target/load.lock; zmodload zsh/system
zsystem flock -t 0 $root/target/load.lock 2> /dev/null || { print "another load is running"; exit 1 }
pgrep -f "$root/target/workshop/BakuDrive.uproject" > /dev/null && { print "an Unreal from a stopped load still runs in target/workshop: close it first"; exit 1 }
# The answer of the last load goes first: a city that fails its check must not look like a good one.
answer=$root/target/unreal-city.txt; rm -f $answer
# All tiles are 13 GB on the disk, and most lie in the game as they are: those are not written again. Not after a stopped load, in a trial or a clean start: there the files are needed whole.
known=$root/target/known.json; rm -f $known
[[ -n ${1:-}${BAKU_CLEAN:-} || -e $root/target/workshop || -e $root/target/city-half || ! -f $root/unreal/Content/City/loaded.json ]] || BAKU_ROOT=$root BAKU_PROJECT=$root/unreal python3 $root/tools/unreal_known.py list $known
# BAKU_MAP=keep: the map of the last run was good and lies there whole (a load that fell in Unreal), so it is not made again.
tiles=($root/target/city/tile_*.glb(N))
if [[ ${BAKU_MAP:-} == keep && -e $root/target/workshop ]] && (( $#tiles > 500 )) && grep -q '^ROADS OK' $root/target/citygen.log; then print "the map of the last run is kept"
else BAKU_KNOWN=$known zsh -f $root/tools/citygen/check.zsh > $root/target/citygen.log || { cat $root/target/citygen.log; exit 1 }; fi
# The lanes for the moving cars, from the same city.
# His father's ways on the new streets. A way that no longer goes through is told here, not after an hour of loading.
python3 $root/tools/runs.py $root/target/city/city.json $root/target/city/runs.json > $root/target/runs-made.txt 2>&1 || { tail -1 $root/target/runs-made.txt; exit 1 }
cargo build --release --quiet --manifest-path $root/tools/traffic/Cargo.toml
(cd $root && tools/traffic/target/release/traffic $root/target/city) || exit 1
# The loader uses a few helpers from the game's own code.
$ue/Engine/Build/BatchFiles/Mac/Build.sh BakuDriveEditor Mac Development -project=$root/unreal/BakuDrive.uproject -waitmutex > $root/target/ue-build.log 2>&1 || { grep -E 'error' $root/target/ue-build.log | head -20; exit 1 }
# What did not change since the last time stays loaded. `BAKU_CLEAN=1` throws everything away first.
# The new city is made in a copy of the project, so one can drive in the old one meanwhile. The copy takes no room on this disk (APFS clone).
shop=$root/target/workshop; half=$root/target/city-half
# A load that was stopped half way goes on from there: what it brought in is kept, unless a newer city went in since.
now=$root/unreal/Content/City
if [[ -f $shop/Content/City/loaded.json && ( ! -f $now/loaded.json || $shop/Content/City/loaded.json -nt $now/loaded.json ) ]]; then rm -rf $half; mv $shop/Content/City $half; print "going on with the load that was stopped"; fi
# A clean start brings every tile in anew, 12 GB beside the old ones. Without room for both the old ones go here, where the new map has passed its check. The game in target/app stays, one can play it meanwhile.
free=$(df -g $root | awk 'NR == 2 { print $4 }')
if [[ -n ${BAKU_CLEAN:-} && -z ${1:-} && -d $now ]] && (( free < 30 )) && ! pgrep -f "$root/unreal/BakuDrive.uproject" > /dev/null; then print "only $free GB free: the city before goes first"; rm -rf $now; fi
rm -rf $shop; cp -cR $root/unreal $shop
[[ -d $half ]] && { rm -rf $shop/Content/City; mv $half $shop/Content/City }
[[ -n ${BAKU_CLEAN:-} ]] && rm -rf $shop/Content/City
mkdir -p $shop/Content/City
BAKU_ROOT=$root BAKU_PROJECT=$shop BAKU_ONLY=${1:-} python3 $root/tools/unreal_known.py
rm -f $shop/Content/City/Ground_*(N)
# The load starts Unreal again and again, half an hour long: it reads its own copy, so nobody changes the script under its feet.
own=$root/target/load-tools; mkdir -p $own; cp $root/tools/unreal_*.py $own/; script=$own/unreal_city.py
paints() { PROJECT=$shop zsh -f $root/tools/paint-check.zsh "$@" || { print "UNREAL CITY FAILED: a paint"; exit 1 } }
fell=0; checked=
while true; do
rm -f $answer $shop/Content/City/Baku.umap
BAKU_TOOLS=$own BAKU_ROOT=$root BAKU_PROJECT=$shop BAKU_ONLY=${1:-} $ue/Engine/Binaries/Mac/UnrealEditor-Cmd $shop/BakuDrive.uproject /Engine/Maps/Entry -ExecutePythonScript=$script -unattended -nosplash -nullrhi -stdout > $log 2>&1 || true
grep -ahoE 'LogPython: Error.*' $log | head -20 || true
# Unreal falls over once in a while. What was brought in before that is noted, so the next start goes on from there; three times is too often.
# A mistake in the script itself is there the next time too.
[[ -f $answer ]] || ! grep -aq "Python script executed with errors" $log || { print "UNREAL CITY FAILED: a mistake in tools/unreal_city.py, see $log"; exit 1 }
[[ -f $answer ]] || { cp $log $log.fell; (( ++fell <= 2 )) && { print "Unreal stopped by itself, again from there (see $log.fell)"; continue }; print "UNREAL CITY FAILED: no answer, see $log"; exit 1 }
cat $answer
# The models come first: does the graphics chip take their paints?
grep -q 'files of models are in, 0 more' $answer && { paints; checked=1 }
# It takes the tiles in some at a time, each time with a fresh memory.
grep -q '^MORE' $answer || break
[[ "$(<$answer)" != "${last:-}" ]] || { print "UNREAL CITY FAILED: no tile came in, see $log"; exit 1 }
last=$(<$answer)
done
grep -q '^UNREAL CITY OK' $answer || exit 1
# A load that went on after a stop had its models already, and one without a new tile brings none.
[[ -n $checked ]] || paints
# The paints that can bend come last, made out of the others.
[[ ! -d $shop/Content/Dents ]] || paints /Game/Dents
[[ -n ${1:-} ]] && { print "only a test: it stays in target/workshop, the game keeps its city"; exit 0 }
# Change places only when nobody drives. The city before stays in target/city-before until tools/app.zsh packs the new one and needs the room.
told=
while pgrep -f "$root/unreal/BakuDrive.uproject" > /dev/null; do
  [[ -n $told ]] || { print "The new city is ready and waits until the game is closed."; told=1 }
  sleep 3
done
if [[ -d $now ]]; then rm -rf $root/target/city-before; mv $now $root/target/city-before; fi
mv $shop/Content/City $now
# What the evening and the dents need is made beside the city, and goes with it.
for part in Night Dents; do [[ ! -d $shop/Content/$part ]] || { mkdir -p $root/unreal/Content/$part; cp -R $shop/Content/$part/ $root/unreal/Content/$part/ } done
cp -c $shop/Content/Vehicles/SportsCar/PA_SportsCar.uasset $root/unreal/Content/Vehicles/SportsCar/PA_SportsCar.uasset
rm -rf $shop
# The plain files of the map are in the city now. The tool makes them again each time.
find $root/target/city -maxdepth 1 \( -name '*.glb' -o -name '*.glb.mark' -o -name '*.small' \) -delete
print "THE NEW CITY IS IN"
