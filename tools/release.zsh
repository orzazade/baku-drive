#!/bin/zsh -f
# Makes the app for players, in target/release: the tested city of target/app with Unreal's program for finished games ("Shipping"). It is faster, writes no logs,
# and has no memory counter, the part that falls over in some 5 % of the starts of the other one. Ends with RELEASE OK.
#   tools/release.zsh        after tools/app.zsh and its tests
set -eu
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; from=$root/target/app/BakuDrive.app; out=$root/target/release; log=$root/target/release.log
source $root/tools/room.zsh
[[ -x $from/Contents/MacOS/BakuDrive ]] || { print "RELEASE FAILED: there is no app yet, run tools/app.zsh first"; exit 1 }
for f in $root/unreal/Source/**/*(.N); do [[ $f -nt $from/Contents/MacOS/BakuDrive ]] && { print "RELEASE FAILED: ${f#$root/} is newer than the tested app"; exit 1 }; done
$ue/Engine/Build/BatchFiles/Mac/Build.sh BakuDrive Mac Shipping -project=$root/unreal/BakuDrive.uproject -waitmutex > $log 2>&1 || { grep -aE "error|Error" $log | head -20 | cut -c1-300; print "RELEASE FAILED, see $log"; exit 1 }
new=$root/unreal/Binaries/Mac/BakuDrive-Mac-Shipping
[[ -x $new ]] || new=$root/unreal/Binaries/Mac/BakuDrive-Mac-Shipping.app/Contents/MacOS/BakuDrive-Mac-Shipping
[[ -x $new ]] || { print "RELEASE FAILED: no program came out, see $log"; exit 1 }
mkdir -p $out; rm -rf $out/BakuDrive.app
# A clone: the 7 GB of the city lie on the disk once.
cp -cR $from $out/
app=$out/BakuDrive.app
cp $new $app/Contents/MacOS/BakuDrive; strip -x $app/Contents/MacOS/BakuDrive 2>> $log || true
# The compiler writes the folder of every code file into the program. The name of its maker goes, by one of the same length.
me=${HOME:t}; other=baku-drive-builders-of-the-open-city; other=${(r:$#me::-:)other}
LC_ALL=C ME=$me OTHER=$other perl -pi -e 'BEGIN { $a = $ENV{ME}; $b = $ENV{OTHER}; ($c, $d) = map { join("", map { "$_\0" } split //) } $a, $b } s/\Q$a\E/$b/g; s/\Q$c\E/$d/g' $app/Contents/MacOS/BakuDrive
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier io.github.baku-drive" $app/Contents/Info.plist
cp $root/share/CREDITS.md $root/share/GAME-LICENSE.md $app/Contents/Resources/; cp $root/art/letters/OFL.txt $app/Contents/Resources/FiraSans-OFL.txt; cp $root/unreal/Source/BakuDrive/ProjectRide/LICENSE $app/Contents/Resources/ProjectRide-LICENSE.txt
# Without the right to be looked into by a debugger, which the tested app has.
codesign --force --sign - $app >> $log 2>&1 || { print "RELEASE FAILED: the system does not take the app, see $log"; exit 1 }
# The plain files of the city lie packed in there, where a search over the finished app cannot see them.
inside=$out/inside; rm -rf $inside; for pak in $app/Contents/UE/BakuDrive/Content/Paks/*.pak; do $ue/Engine/Binaries/Mac/UnrealPak $pak -extract $inside >> $log 2>&1; done
[[ -f $inside/BakuDrive/Content/City/Data/city.json ]] || { print "RELEASE FAILED: the plain files could not be looked at, see $log"; exit 1 }
named=$(LC_ALL=C grep -r -a -l $me $inside || true); [[ -z $named ]] || { print "RELEASE FAILED: the name of the maker's folder is in:\n${named//$inside\//}"; exit 1 }
# It says nothing, so a picture is the proof that it started and has a city.
shot=$out/shot; mkdir -p $shot; rm -f $shot/*.png(N); print "novembr 6774 601 -15.0 6735 611 -14.1" > $out/view.txt
$app/Contents/MacOS/BakuDrive -BakuViews=$out/view.txt -BakuShots=$shot -unattended -nosplash -nosound -windowed -ResX=1280 -ResY=720 > $out/start.txt 2>&1 & me=$!
for i in {1..240}; do kill -0 $me 2> /dev/null || break; sleep 1; done
kill -0 $me 2> /dev/null && { kill $me; print "RELEASE FAILED: it did not end by itself"; exit 1 }
seen=($shot/*.png(N)); (( $#seen )) || { print "RELEASE FAILED: no picture came out of it"; exit 1 }
print "$app, $(du -sh $app | cut -f1), picture: $seen[1]"
print "RELEASE OK"
