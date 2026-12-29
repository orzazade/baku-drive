#!/bin/zsh -f
# Pictures of the metro on an empty map: no city, no pack, the code of tools/metro-build.zsh. To target/metro/look.
#   tools/metro-look.zsh <list> [more words for the game]      each line: name, clock in seconds, from x y z, to x y z (metres of the city's map), and if wanted another brightness of the eye, or "off"
#   with -BakuMetroCityEye there are the sun, the sky and the eye of the city
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; list=${1:A}; out=$root/target/metro/look
source $root/tools/room.zsh
mkdir -p $out; rm -f $out/*.png(N)
$ue/Engine/Binaries/Mac/UnrealEditor-Cmd $root/unreal/BakuDrive.uproject "/Engine/Maps/Entry?game=/Script/Engine.GameModeBase" -game -RenderOffScreen -ResX=1280 -ResY=720 -unattended -nosplash -nosound -BakuMetroViews=$list -BakuShots=$out "${@:2}" > $root/target/metro/look.log 2>&1 || true
want=$(grep -c . $list); have=$(ls $out/*.png(N) | wc -l)
print "LOOK: $(( have )) of $want pictures in $out"; (( have == want ))
