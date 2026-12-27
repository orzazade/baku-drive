#!/bin/zsh -f
# The app for filming: a copy of target/app (it takes no room, the disk shares it) with the newest program in it. Ends with FILM APP OK.
set -eu
root=${0:A:h:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; app=$root/target/film/BakuDrive.app; log=$root/target/film/build.log
mkdir -p $root/target/film
$ue/Engine/Build/BatchFiles/Mac/Build.sh BakuDrive Mac Development -project=$root/unreal/BakuDrive.uproject -waitmutex > $log 2>&1 || { grep -aE "error[: ]" $log | head -12 | cut -c1-300; print "FILM APP FAILED, see $log"; exit 1 }
from=$root/target/app/BakuDrive.app
[[ -d $app && ! $from/Contents/UE/BakuDrive/Content/Paks/BakuDrive-Mac.ucas -nt $app/Contents/UE/BakuDrive/Content/Paks/BakuDrive-Mac.ucas ]] || { rm -rf $app; cp -c -R -p $from $app }
codesign -d --entitlements $root/target/film/rights --xml $from 2>> $log
cp $root/unreal/Binaries/Mac/BakuDrive $app/Contents/MacOS/BakuDrive
codesign --force --sign - --entitlements $root/target/film/rights $app >> $log 2>&1
print "FILM APP OK"
