#!/bin/zsh -f
# Brings the metro into the game: its pieces to unreal/Content/Metro, and the list of all lines, stations and trains to unreal/Content/Metro/Data. Ends with METRO PIECES OK. The city is not touched and need not be there.
#   tools/unreal-metro.zsh            first makes the models and the lines (tools/metro-models.zsh, tools/metro.zsh); CITY=<folder> for the ground of another city than target/city
# It works in a small game of its own beside the real one: that starts in seconds. Then pack the game again (tools/app.zsh).
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; work=$root/target/metro; small=$work/small; answer=$work/answer.txt
$root/tools/metro-models.zsh | tail -1; $root/tools/metro.zsh '' ${CITY:-} > $work/lines.txt 2>&1 || { tail -20 $work/lines.txt; exit 1 }; tail -1 $work/lines.txt
# The lit signs of the trains, drawn again when a station or the drawing has changed.
key=$(cat $root/tools/metro_signs.py $work/src/metro-train/signs.py <(python3 -c 'import json, sys; print([s["name"] for s in json.load(open(sys.argv[1]))["stations"]])' $work/metro.json) | md5 -q)
[[ -f $work/signs.png && $(cat $work/signs.key 2> /dev/null) == $key ]] || { blender -b --factory-startup --python-exit-code 1 --python $root/tools/metro_signs.py -- $work/src/metro-train $work/metro.json $work/signs.png > $work/signs.log 2>&1 || { print "METRO PIECES FAILED, see $work/signs.log"; exit 1 }; print $key > $work/signs.key }
source $root/tools/room.zsh
mkdir -p $small/Content; rm -rf $small/Content/Metro; rm -f $answer
print '{"FileVersion":3,"EngineAssociation":"5.8","Plugins":[{"Name":"PythonScriptPlugin","Enabled":true},{"Name":"EditorScriptingUtilities","Enabled":true}]}' > $small/MetroPieces.uproject
cp -cR $root/unreal/Config $small/ 2> /dev/null || true
METRO=$work METRO_ANSWER=$answer $ue/Engine/Binaries/Mac/UnrealEditor-Cmd $small/MetroPieces.uproject -run=pythonscript -script=$root/tools/unreal_metro.py -unattended -nosplash -nullrhi > $work/unreal.log 2>&1 || true
[[ -f $answer ]] || { grep -aE "Traceback|Error:|assert" $work/unreal.log | head -8 | cut -c1-300; print "METRO PIECES FAILED, see $work/unreal.log"; exit 1 }
mkdir -p $small/Content/Metro/Data; cp $work/metro.json $small/Content/Metro/Data/
rm -rf $root/unreal/Content/Metro; cp -cR $small/Content/Metro $root/unreal/Content/
# What was only there for the way in.
rm -rf $small/Content/Metro $work/unreal
cat $answer
