#!/bin/zsh -f
# Makes only the paints (materials) again, without loading the city: about a minute. Ends with LOOKS OK.
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; log=$root/target/looks.log
rm -f $root/target/looks.txt
print "import sys; sys.path.insert(0, '$root/tools'); import unreal, unreal_looks; unreal_looks.make(); open('$root/target/looks.txt', 'w').write('LOOKS OK')" > $root/target/looks.py
BAKU_ROOT=$root $ue/Engine/Binaries/Mac/UnrealEditor-Cmd $root/unreal/BakuDrive.uproject /Engine/Maps/Entry -ExecutePythonScript=$root/target/looks.py -unattended -nosplash -nullrhi -stdout > $log 2>&1 || true
grep -hoE 'LogPython: Error.*' $log | head -20 || true
[[ -f $root/target/looks.txt ]] && print "LOOKS OK" || { print "LOOKS FAILED, see $log"; exit 1 }
