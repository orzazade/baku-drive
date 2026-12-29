#!/bin/zsh -f
# A robot goes by metro: in at one station, down, into a train, out at the next one and up into the street. Ends with METRO RIDE OK. About six minutes, most of it moving stairs.
#   tools/metro-test.zsh [more words for the game]      in the finished app with the city; SHOTS=<folder> for pictures
#   STAGE=1 tools/metro-test.zsh                        on an empty map without the city, with the code of tools/metro-build.zsh; it begins and ends inside the gates
#   other stations, neighbours on one line: -BakuMetroFrom=Nizami "-BakuMetroTo=Cəfər Cabbarlı"; NAME=<word> keeps the report apart. All that are built: tools/metro-rides.zsh
#   to see it fail: -BakuMetroSpoil=doors or -BakuMetroSpoil=stop
set -eu
root=${0:A:h:h}; name=metro-test${NAME:+-$NAME}; report=$root/target/$name.txt; log=$root/target/$name.log; rm -f $report
source $root/tools/room.zsh
if [[ -n ${STAGE:-} ]]; then
  ue=${UE:-/Users/Shared/Epic Games/UE_5.8}
  game=($ue/Engine/Binaries/Mac/UnrealEditor-Cmd $root/unreal/BakuDrive.uproject "/Engine/Maps/Entry?game=/Script/Engine.GameModeBase" -game)
else source $root/tools/game.zsh; fi
# As fast as it can, sixty even steps a second. With pictures it draws; REAL=1 runs at the real speed, to see what a player would see.
extra=(-nullrhi -nosound -benchmark -fps=60)
[[ -z ${SHOTS:-} ]] || { mkdir -p $SHOTS; rm -f $SHOTS/*.png(N); extra=(-RenderOffScreen -ResX=1280 -ResY=720 -nosound -benchmark -fps=30 -BakuShots=${SHOTS:A}) }
[[ -z ${REAL:-} ]] || extra=(-RenderOffScreen -ResX=1920 -ResY=1080 -nosound)
$game $extra -unattended -nosplash -BakuMetroTest -BakuReport=$report "$@" > $log 2>&1 || true
[[ -f $report ]] || { grep -aE "Fatal|Assert|Error:" $log | head -8 | cut -c1-240; print "METRO RIDE FAILED: no report, see $log"; exit 1 }
cat $report; tail -1 $report | grep -q "^METRO RIDE OK"
