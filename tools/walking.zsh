#!/bin/zsh -f
# Puts Epic's own walking into the game: tools/walking.zsh <folder GameAnimationSample>
# Get the free "Game Animation Sample" of Epic for Unreal 5.8 first (Fab, for use with Unreal only), and run tools/people.zsh before: the player is one of those people. Nothing of it goes into git;
# without it the player walks by our own code. Ends with WALKING OK, whatever goes wrong with WALKING FAILED.
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; blender=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; project=${PROJECT:-$root/unreal}; work=$root/target/walking
why="stopped"; trap '[[ -z $why ]] || print "WALKING FAILED: $why"' EXIT; trap 'exit 130' INT TERM HUP
(( $# == 1 )) && [[ -d $1/Content/Blueprints ]] || { why="which folder? tools/walking.zsh <folder GameAnimationSample>"; exit 2 }
source=${1:A}; mkdir -p $work
# Not while the game is packed out of the same folders.
source $root/tools/room.zsh
# Our man first: up to here nothing in the game has changed.
why="see $work/dress.log"
$blender -b --factory-startup --python-exit-code 1 -P $root/art/people/people.py -- ${PEOPLE_WORK:-$root/target/people}/parts $work bones > $work/dress.log 2>&1 || { tail -5 $work/dress.log; exit 1 }
grep "^PLAYER OK" $work/dress.log
why="the sample was not copied"
# Away before Unreal starts: a thing that is deleted inside Unreal still holds its name, and the new one cannot be made.
rm -f $work/answer.txt; rm -rf $project/Content/Walking
/usr/bin/python3 $root/tools/walking_parts.py $source/Content $project/Content
why="see $work/unreal.log. Until this ends well the player walks by our own code"
PLAYER=$work/Player.glb WALKING_ANSWER=$work/answer.txt $ue/Engine/Binaries/Mac/UnrealEditor-Cmd $project/BakuDrive.uproject -run=pythonscript -script=$root/tools/unreal_walking.py -unattended -nosplash -nullrhi -stdout > $work/unreal.log 2>&1 || true
[[ -f $work/answer.txt ]] || exit 1
/usr/bin/grep -v "WALKING FAILED" $work/answer.txt; grep -q '^WALKING OK' $work/answer.txt; why=
