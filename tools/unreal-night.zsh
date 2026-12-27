#!/bin/zsh -f
# Makes the light of the evening and the night (tools/unreal_night.py), and buildings that stay whole from far away (tools/unreal_far.py), on the city that is there, without loading it again: some minutes. Ends with NIGHT OK. A load of the city does it too.
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; log=$root/target/night.log answer=$root/target/unreal-night.txt
source $root/tools/room.zsh
rm -f $answer $root/target/unreal-far.txt $root/target/unreal-dents.txt $root/target/unreal-film.txt
print "exec(open('$root/tools/unreal_night.py').read(), {'__file__': '$root/tools/unreal_night.py'}); exec(open('$root/tools/unreal_far.py').read(), {}); exec(open('$root/tools/unreal_dents.py').read(), {})" > $root/target/night.py
# The father's map, once somebody has drawn it (art/film/paper.py).
[[ ! -f $root/target/film/paper/paper.png ]] || print "exec(open('$root/tools/unreal_film.py').read(), {})" >> $root/target/night.py
BAKU_ROOT=$root $ue/Engine/Binaries/Mac/UnrealEditor-Cmd $root/unreal/BakuDrive.uproject /Engine/Maps/Entry -ExecutePythonScript=$root/target/night.py -unattended -nosplash -nullrhi -stdout > $log 2>&1 || true
grep -hoE 'LogPython: Error.*' $log | head -20 | cut -c1-500 || true
[[ -f $answer ]] && cut -c1-1500 $answer || { print "NIGHT FAILED, see $log"; exit 1 }
[[ -f $root/target/unreal-far.txt ]] && cat $root/target/unreal-far.txt || { print "FAR FAILED, see $log"; exit 1 }
[[ -f $root/target/unreal-dents.txt ]] && cat $root/target/unreal-dents.txt || { print "DENTS FAILED, see $log"; exit 1 }
[[ ! -f $root/target/film/paper/paper.png ]] || { [[ -f $root/target/unreal-film.txt ]] && cat $root/target/unreal-film.txt || { print "PAPER FAILED, see $log"; exit 1 } }
