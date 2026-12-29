#!/bin/zsh -f
# Brings the motorcycle into the game, to unreal/Content/Bike: its moving parts, its paint, its rough shape for falling, and the limbs of the rider for falling. Ends with BIKE OK.
#   tools/bike-model.zsh [folder with Voge525DSX.glb]     else target/moto/voge. The rider's limbs need tools/walking.zsh before
# It works in a small game of its own beside the real one: that starts in seconds, and the city needs no memory for it. Then pack the game again (tools/app.zsh).
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; work=$root/target/bike-model; small=$work/small; answer=$work/answer.txt
from=${1:-$root/target/moto/voge}; [[ -d $from ]] || from=$(git -C $root worktree list --porcelain | head -1 | cut -d' ' -f2-)/target/moto/voge
[[ -f $from/Voge525DSX.glb && -f $from/Voge525DSXHit.glb ]] || { print "BIKE FAILED: no Voge525DSX.glb in $from"; exit 2 }
mkdir -p $small/Content/Walking $small/Content/People; rm -rf $small/Content/Bike; rm -f $answer
print '{"FileVersion":3,"EngineAssociation":"5.8","Plugins":[{"Name":"PythonScriptPlugin","Enabled":true},{"Name":"EditorScriptingUtilities","Enabled":true}]}' > $small/BikeModel.uproject
cp -cR $root/unreal/Config $small/ 2> /dev/null || true
for x in Player Player_Skeleton M_Player; do [[ ! -f $root/unreal/Content/Walking/$x.uasset ]] || cp -c $root/unreal/Content/Walking/$x.uasset $small/Content/Walking/; done
[[ ! -f $root/unreal/Content/People/T_Faces.uasset ]] || cp -c $root/unreal/Content/People/T_Faces.uasset $small/Content/People/
BIKE=${from:A} BIKE_WORK=$work BIKE_ANSWER=$answer $ue/Engine/Binaries/Mac/UnrealEditor-Cmd $small/BikeModel.uproject -run=pythonscript -script=$root/tools/unreal_bike.py -unattended -nosplash -nullrhi -stdout > $work/unreal.log 2>&1 || true
[[ -f $answer ]] || { grep -aE "Traceback|Error:|assert" $work/unreal.log | head -8 | cut -c1-300; print "BIKE FAILED, see $work/unreal.log"; exit 1 }
rm -rf $root/unreal/Content/Bike; cp -cR $small/Content/Bike $root/unreal/Content/
cat $answer
