#!/bin/zsh -f
# The motorcycle in the real city at once: builds the program and puts it into a copy of the packed game (target/bike-app, it takes no room, the disk shares it). Ends with BIKE APP OK.
#   APP=<folder>/BakuDrive.app tools/bike-app.zsh     another packed game to copy. A copy without the model shows a plain box.
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; app=$root/target/bike-app/BakuDrive.app; log=$root/target/bike-app/build.log
from=${APP:-$root/target/app/BakuDrive.app}
# In a second work folder of git the packed game lies in the first one.
[[ -d $from ]] || from=$(git -C $root worktree list --porcelain | head -1 | cut -d' ' -f2-)/target/app/BakuDrive.app
mkdir -p $root/target/bike-app
$ue/Engine/Build/BatchFiles/Mac/Build.sh BakuDrive Mac Development -project=$root/unreal/BakuDrive.uproject -waitmutex -MaxParallelActions=${JOBS:-6} > $log 2>&1 || { grep -aE "error[: ]" $log | sort -u | head -12 | cut -c1-300; print "BIKE APP FAILED, see $log"; exit 1 }
paks=Contents/UE/BakuDrive/Content/Paks/BakuDrive-Mac.ucas
[[ -d $app && ! $from/$paks -nt $app/$paks ]] || { rm -rf $app; cp -c -R -p $from $app }
codesign -d --entitlements $root/target/bike-app/rights --xml $from 2>> $log
cp $root/unreal/Binaries/Mac/BakuDrive $app/Contents/MacOS/BakuDrive
codesign --force --sign - --entitlements $root/target/bike-app/rights $app >> $log 2>&1
print "BIKE APP OK"
