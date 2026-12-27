#!/bin/zsh -f
# Makes the people on the pavements out of Epic's City Sample Crowds and puts them into the game: tools/people.zsh <folder CitySampleCrowd> [export|dress|bring ...]
# Get "City Sample Crowds" from Epic first (free, for use with Unreal only). Nothing of it goes into git; without it the game runs with empty pavements. Ends with PEOPLE READY.
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; blender=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; source=${1:A}; shift; steps=("$@"); (( $#steps )) || steps=(export dress bring)
work=${PEOPLE_WORK:-$root/target/people}; mkdir -p $work/project/Content; project=$work/project/People.uproject
[[ -f $project ]] || print '{ "FileVersion": 3, "EngineAssociation": "5.8", "Plugins": [ { "Name": "PythonScriptPlugin", "Enabled": true }, { "Name": "EditorScriptingUtilities", "Enabled": true }, { "Name": "HairStrands", "Enabled": true }, { "Name": "RigLogic", "Enabled": true }, { "Name": "GLTFExporter", "Enabled": true } ] }' > $project
ln -sfn $source $work/project/Content/CitySampleCrowd; [[ -d $root/unreal/Content/Characters ]] && ln -sfn $root/unreal/Content/Characters $work/project/Content/Characters
# When Unreal falls it leaves a crash reporter behind that can eat a processor for hours: the ones this step left are stopped, others stay.
editor() {
  local p was=(${(f)"$(pgrep -f 'CrashReport-UE-(People|BakuDrive)-')"})
  $ue/Engine/Binaries/Mac/UnrealEditor-Cmd "$@" -unattended -nosplash -stdout || true
  for p in ${(f)"$(pgrep -f 'CrashReport-UE-(People|BakuDrive)-')"}; do (( $was[(Ie)$p] )) || kill $p || true; done
}
if (( $steps[(Ie)export] )); then
  rm -f $work/parts/answer.txt; PEOPLE_HERE=$root/art/people PEOPLE_OUT=$work/parts editor $project -run=pythonscript -script=$root/art/people/export.py -AllowCommandletRendering -RenderOffscreen > $work/export.log 2>&1
  cat $work/parts/answer.txt || true; grep -q "PEOPLE OK" $work/parts/answer.txt || { print "PEOPLE FAILED, see $work/export.log"; exit 1 }
fi
if (( $steps[(Ie)dress] )); then
  $blender -b --factory-startup --python-exit-code 1 -P $root/art/people/people.py -- $work/parts $work/made > $work/dress.log 2>&1 || { tail -5 $work/dress.log; print "PEOPLE FAILED, see $work/dress.log"; exit 1 }
  grep -E "^(FIGURE|PEOPLE)" $work/dress.log
fi
if (( $steps[(Ie)bring] )); then
  rm -f $work/bring.txt; PEOPLE=$work/made PEOPLE_ANSWER=$work/bring.txt editor $root/unreal/BakuDrive.uproject /Engine/Maps/Entry -ExecutePythonScript=$root/tools/unreal_people.py -nullrhi > $work/bring.log 2>&1
  cat $work/bring.txt || true; grep -E "PEOPLE [A-Z]" $work/bring.log | cut -c1-160; grep -q "PEOPLE OK" $work/bring.txt || { print "PEOPLE FAILED, see $work/bring.log"; exit 1 }
  mkdir -p $root/unreal/Content/City/Data; cp $work/made/people.json $root/unreal/Content/City/Data/people.json
fi
print "PEOPLE READY"
