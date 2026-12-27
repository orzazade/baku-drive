#!/bin/zsh -f
# Copies the parts of Unreal's own car example that the game uses. They stay out of git: every Unreal 5.8 install has them.
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; to=$root/unreal/Content
[[ -d $ue/Templates/TP_VehicleAdv ]] || { print -u2 "No Unreal 5.8 at $ue (set UE=...)"; exit 1 }
mkdir -p $to
cp -R $ue/Templates/TP_VehicleAdv/Content/VehicleTemplate $to/
rm -rf $to/VehicleTemplate/Blueprints/OffroadCar
cp -R $ue/Templates/TemplateResources/Standard/Vehicles/Content/. $to/Vehicles
cp -R $ue/Templates/TemplateResources/High/Input/Content/. $to/Input
# The body of the player on foot, as every Unreal project gets it: Unreal's grey figure and how it walks.
mkdir -p $to/Characters
cp -R $ue/Templates/TemplateResources/High/Characters/Content/Mannequins $to/Characters/
chmod -R u+w $to
# Ours: the paints of tyre marks and smoke, the pieces things break into, the sounds.
blender=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
$blender -b --factory-startup --python-exit-code 1 -P $root/art/pieces/pieces.py > $root/target/pieces.log 2>&1 || { print -u2 "SETUP FAILED: no pieces, see $root/target/pieces.log"; exit 1 }
for one in tyres pieces; do
  $ue/Engine/Binaries/Mac/UnrealEditor-Cmd $root/unreal/BakuDrive.uproject -run=pythonscript -script=$root/tools/unreal_$one.py -unattended -nosplash -nullrhi -stdout > $root/target/unreal-$one.log 2>&1 || true
done
[[ -f $to/Tyres/M_TyreSmoke.uasset && -f $to/Pieces/M_BitGlass.uasset ]] || { print -u2 "SETUP FAILED: no paints, see $root/target/unreal-tyres.log and unreal-pieces.log"; exit 1 }
python3 -I $root/tools/sounds.py
print "SETUP OK"
