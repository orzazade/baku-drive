#!/bin/zsh -f
# Builds the game's code for the editor, so that the metro can be looked at on its empty stage (tools/metro-look.zsh) without the city and without a pack. Without what a debugger wants: that is 2 GB.
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}
# No turn of its own (tools/room.zsh): it takes a minute and little memory.
$ue/Engine/Build/BatchFiles/Mac/Build.sh BakuDriveEditor Mac Development -project=$root/unreal/BakuDrive.uproject -waitmutex -NoDebugInfo > $root/target/ue-build.log 2>&1 || { grep -E "[Ee]rror" $root/target/ue-build.log | sort -u | head -20 | cut -c1-260; print "BUILD FAILED"; exit 1 }
print "BUILD OK"
