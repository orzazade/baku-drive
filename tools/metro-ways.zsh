#!/bin/zsh -f
# Is any way of any station blocked? The player goes through every gate, his capsule everywhere it can get, and out again. Ends with METRO WAYS OK. No pictures.
#   tools/metro-ways.zsh [more words for the game]      in the finished app with the city: every station, what of the city stands in it, and is it in his way
#   STAGE=1 tools/metro-ways.zsh -BakuMetroWalls        on an empty map, with walls put through every station
#   STAGE=1 tools/metro-ways.zsh -BakuMetroStreet       on an empty map, with a piece of street and a block on it at every gate, and some gates without a street, which have to stay shut
#   … -BakuMetroStreet=<file of tools/metro_passages.py>   the same with the real ways under the street
#   some stations: "-BakuMetroFrom=Sahil,28 May"; another list: -BakuMetroList=<file>; to see it fail: -BakuMetroSpoil=city
set -eu
root=${0:A:h:h}; name=metro-ways${NAME:+-$NAME}; report=$root/target/$name.txt; log=$root/target/$name.log; rm -f $report
source $root/tools/room.zsh
if [[ -n ${STAGE:-} ]]; then
  ue=${UE:-/Users/Shared/Epic Games/UE_5.8}
  game=($ue/Engine/Binaries/Mac/UnrealEditor-Cmd $root/unreal/BakuDrive.uproject "/Engine/Maps/Entry?game=/Script/Engine.GameModeBase" -game)
else source $root/tools/game.zsh; fi
$game -nullrhi -nosound -benchmark -fps=30 -unattended -nosplash -BakuMetroWays -BakuReport=$report "$@" > $log 2>&1 || true
[[ -f $report ]] || { grep -aE "Fatal|Assert|Error:" $log | head -8 | cut -c1-240; print "METRO WAYS FAILED: no report, see $log"; exit 1 }
cat $report; tail -1 $report | grep -q "^METRO WAYS OK"
