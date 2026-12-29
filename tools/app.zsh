#!/bin/zsh -f
# Makes the finished app: Baku Drive without Unreal's editor around it, in target/app. Ends with APP OK.
#   tools/app.zsh            needs the city of tools/unreal-city.zsh; the first time is slow
#   tools/app.zsh code       only the program inside the app is new: when nothing but unreal/Source (and the plain lists of Content/Metro/Data) changed. Two minutes, and none of the memory
set -eu; setopt extendedglob
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; out=$root/target/app; log=$root/target/app.log
# The city before the new one and what a stopped pack left go first, or the room it takes stops the pack that would have taken it away. room.zsh does it when it is
# this tool's turn: another pack may be at work on the same folders.
# Unreal's own store (Zen) keeps the pack before for ever, 7 GB of it: this game's old packs go out of it. Nothing else in there is touched, and nobody else's Unreal may be running.
old_cook() {
  local store="$HOME/Library/Application Support/Epic/UnrealEngine/Common/Zen"; local zen=$store/Install/zen
  [[ -x $zen && -d $store/Data ]] && ! pgrep -x zenserver > /dev/null || return 0
  "$store/Install/zenserver" --port 8558 --data-dir "$store/Data" --owner-pid $$ > /dev/null 2>&1 &
  repeat 20; do "$zen" project ls > /dev/null 2>&1 && break; sleep 0.5; done
  # The shapes to bump into of every tile we ever loaded lie there too, 10 GB on 28 Dec 2026; those of today are made again in the pack, some 3 minutes.
  "$zen" cache drop --namespace ue.ddc --bucket legacychaosgeometrydata > /dev/null 2>&1 || true
  forget; sleep 12; "$zen" down > /dev/null 2>&1 || true
}
# What this game has in the store that runs now.
forget() {
  local p zen="$HOME/Library/Application Support/Epic/UnrealEngine/Common/Zen/Install/zen"
  for p in ${(f)"$("$zen" project ls 2> /dev/null | awk -v at="$root/" 'index($0, at) { print $1 }')"}; do "$zen" project drop $p --dryrun=false > /dev/null 2>&1 || true; done
  "$zen" gc --smallobjects > /dev/null 2>&1 || true
}
[[ ${1:-} == code || ! -f $root/unreal/Content/City/Baku.umap ]] || { need=34; make_room() { rm -rf $root/target/city-before $root/unreal/Saved/StagedBuilds; old_cook } }	# measured 28 Dec 2026: from 31 GB it went down to 17.5
source $root/tools/room.zsh
[[ -f $root/unreal/Content/City/Baku.umap ]] || { print "The city is not made yet. Run: zsh -f $root/tools/unreal-city.zsh"; exit 1 }
# Starts the game once, without pictures. The very first start of a new program is slow, and then Unreal's own memory counter sometimes falls (FLLMTracker, not
# in a released game): that one does not count, and it happens here and not to who plays first.
starts() { local try; for try in 1 2; do
  $1/Contents/MacOS/BakuDrive -unattended -nosplash -nosound -nullrhi -stdout -FullStdOutLogOutput -ExecCmds=quit > $root/target/app-start.log 2>&1 && grep -aq "Ground: [1-9]" $root/target/app-start.log && { sees $1; return }
done; return 1 }
# And once with a picture: without one the graphics chip does nothing, and what is too much for it stays unseen (28 Dec 2026: more fine shapes than Nanite had room for; the
# metro's test without a picture was green on a game that fell at the first picture).
sees() {
  local eyes=$root/target/app-eyes; rm -rf $eyes; mkdir -p $eyes; print "street -1423.2 -1172.2 90.2 -1443.8 -1149.6 88.1 75" > $eyes/view.txt
  $1/Contents/MacOS/BakuDrive -BakuViews=$eyes/view.txt -BakuShots=$eyes -unattended -nosplash -nosound -RenderOffScreen -ResX=1280 -ResY=720 -stdout -FullStdOutLogOutput > $eyes/log.txt 2>&1
  local pictures=($eyes/*.png(N)); (( $#pictures )) && return 0
  cp $eyes/log.txt $root/target/app-start.log; grep -a -A2 "Fatal error\|root pages" $eyes/log.txt | head -6 | cut -c1-240; print "the new game shows no picture"; return 1 }
if [[ ${1:-} == code ]]; then
  app=$out/BakuDrive.app; packed=$app/Contents/UE/BakuDrive/Content/Paks/BakuDrive-Mac.ucas
  [[ -f $packed ]] || { print "APP FAILED: there is no app yet, run it without 'code' first"; exit 1 }
  for f in $root/unreal/Content/**/*.(umap|uasset)(.N) $root/unreal/Content/City/Data/**/*(.N) $root/unreal/Content/(Driving|Sounds)/**/*(.N) $root/unreal/Config/**/*(.N); do [[ $f -nt $packed ]] && { print "APP FAILED: ${f#$root/} is newer than the city in the app, run it without 'code'"; exit 1 }; done
  $ue/Engine/Build/BatchFiles/Mac/Build.sh BakuDrive Mac Development -project=$root/unreal/BakuDrive.uproject -waitmutex > $log 2>&1 || { grep -aE "error|Error" $log | head -20 | cut -c1-300; print "APP FAILED, see $log"; exit 1 }
  new=$root/unreal/Binaries/Mac/BakuDrive
  [[ -x $new ]] || { print "APP FAILED: no program came out, see $log"; exit 1 }
  pgrep -f "$out/BakuDrive.app/Contents/MacOS" > /dev/null && { print "APP FAILED: the game is open, close it first"; exit 1 }
  rm -f $root/target/app.rights; codesign -d --entitlements $root/target/app.rights --xml $app 2>> $log
  # The program before stays beside until the new one has started once.
  cp -c $app/Contents/MacOS/BakuDrive $root/target/program-before
  # The plain lists (no pictures, no shapes) lie in a pack of their own, 190 MB beside the 9 GB of the city: it is made again with the lists of the metro that are newer.
  plain=${packed:r}.pak; before=$root/target/plain-before.pak; lists=$root/target/app-lists; fresh=()
  for f in $root/unreal/Content/Metro/Data/*.json(.N); do [[ $f -nt $packed ]] && fresh+=$f || true; done
  if (( $#fresh )); then
    pak=$ue/Engine/Binaries/Mac/UnrealPak; rm -rf $lists; $pak $plain -List > $lists.txt 2>&1; $pak $plain -extract $lists >> $log 2>&1; cp -c $plain $before
    for f in $fresh; do cp $f $lists/BakuDrive/Content/Metro/Data/; done
    awk -F'"' -v at=$lists '/ offset: / { print "\"" at "/" $2 "\" \"../../../" $2 "\"" ($0 ~ /compression: None/ ? "" : " -compress") }' $lists.txt > $lists.in
    $pak $plain.new -create=$lists.in -compressionformats=Oodle >> $log 2>&1; $pak $plain.new -List > $lists.new 2>&1
    (( $(/usr/bin/grep -c ' offset: ' $lists.new) == $(/usr/bin/grep -c ' offset: ' $lists.txt) )) || { rm -f $plain.new; print "APP FAILED: the pack of the plain lists did not come out whole, see $log"; exit 1 }
    mv $plain.new $plain; rm -rf $lists; print "the pack of the plain lists is new: ${(j:, :)fresh:t}"
  fi
  back() { [[ -f $before ]] && cp $before $plain; cp $root/target/program-before $app/Contents/MacOS/BakuDrive; codesign --force --sign - --entitlements $root/target/app.rights $app >> $log 2>&1; print "the program before is back in the app" }
  trap 'back; print "APP FAILED: stopped"; exit 1' INT TERM HUP
  cp $new $app/Contents/MacOS/BakuDrive || { back; print "APP FAILED: no room for the new program"; exit 1 }
  touch $app/Contents/MacOS/BakuDrive
  codesign --force --sign - --entitlements $root/target/app.rights $app >> $log 2>&1 || { back; print "APP FAILED: the system does not take the new program, see $log"; exit 1 }
  # The packed city knows the members of our classes by their order: a new UPROPERTY in one of them and the game falls at the start.
  if starts $app; then
    trap - INT TERM HUP; rm -f $before
    # The compiler's own files (2 GB) make the next build short, but not when the disk is nearly full.
    (( $(df -g $root | awk 'NR == 2 { print $4 }') >= 25 )) || rm -rf $root/unreal/Intermediate/Build/Mac/arm64
    print "APP OK, new program, same city"; exit 0
  fi
  back; print "APP FAILED: the new program falls at the start, see $root/target/app-start.log. Did a class get a new UPROPERTY? Then run it without 'code'"; exit 1
fi
zsh -f $root/tools/paint-check.zsh || { print "APP FAILED: a paint"; exit 1 }
# Without these two the game runs, but his father's ways are off without a word, or his car is as solid as the others.
[[ -s $root/unreal/Content/City/Data/runs.json ]] || { print "APP FAILED: no ways of his father (runs.json), run python3 $root/tools/runs.py"; exit 1 }
[[ -s $root/unreal/Content/City/Data/people.json ]] || { print "APP FAILED: no people (City/Data/people.json), it comes from target/people/made or zsh -f $root/tools/people.zsh"; exit 1 }
python3 -c 'import json, sys; w = json.load(open(sys.argv[1])).get("ways_in"); sys.exit(not w)' $root/unreal/Content/Metro/Data/metro.json || { print "APP FAILED: the metro knows none of its ways in (ways_in in Content/Metro/Data/metro.json): no M, no gate"; exit 1 }
[[ -s $root/unreal/Content/Pieces/M_Remembered.uasset ]] || { print "APP FAILED: no see-through paint (M_Remembered), run tools/unreal_pieces.py in Unreal"; exit 1 }
stage=$root/unreal/Saved/StagedBuilds
rm -rf $stage
# Every piece of ground is named here, so Unreal takes one after the other and forgets it again: the main level does not name them.
ground=($root/unreal/Content/City/Ground_<->.umap(N:t:r)); (( $#ground )) || { print "APP FAILED: the city has no ground, run zsh -f $root/tools/unreal-city.zsh"; exit 1 }
# Unreal keeps the packed city in a small store of its own (Zen), which closes when the last Unreal ends: that is just before the step that reads it, and that step then
# waited 20 minutes for an answer (24 Dec 2026). This script stands in as one more user of the store, so it stays open until the app is there.
zen="$HOME/Library/Application Support/Epic/UnrealEngine/Common/Zen/Install/zen"
{ had=; while kill -0 $$ 2> /dev/null; do
  s=$(pgrep -x zenserver || true); [[ -z $s || $s == $had ]] || { "$zen" attach --owner-pid $$ > /dev/null 2>&1 && had=$s || true }
  sleep 2
done } &
trouble() { grep -aE "error|Error|ERROR" $log | head -20 | cut -c1-300; print "APP FAILED, see $log"; exit 1 }
$ue/Engine/Build/BatchFiles/RunUAT.sh BuildCookRun -map=/Game/City/Baku+/Game/City/${(j:+/Game/City/:)ground} -project=$root/unreal/BakuDrive.uproject -platform=Mac -clientconfig=Development -target=BakuDrive -installed -nop4 -utf8output -unattended \
  -build -cook > $log 2>&1 || trouble
# Packing is a run of its own. In one go with the cooking its question to the store got no answer now and then (twice in two days), though the store answered everyone else in 25 ms.
# When its log does not grow for 90 seconds right after that question, it is stopped and asked again.
family() { local c; for c in $(pgrep -P $1); do family $c; print $c; done }
# Ended for sure, or the old packer would write into the same folder as the next one.
stop() { local p left; kill $@ 2> /dev/null || true; repeat 10; do left=; for p; do kill -0 $p 2> /dev/null && left=1; done; [[ -n $left ]] || return 0; sleep 1; done; kill -9 $@ 2> /dev/null || true }
pack() {
  $ue/Engine/Build/BatchFiles/RunUAT.sh BuildCookRun -project=$root/unreal/BakuDrive.uproject -platform=Mac -clientconfig=Development -target=BakuDrive -installed -nop4 -utf8output -unattended \
    -skipbuild -skipcook -stage -pak -iostore -XcodeBuildOptions="UE_SKIP_STAGEDDATA_SYNC=1" >> $log 2>&1 & local me=$! size=0 now=0 still=0 dropped=
  while kill -0 $me 2> /dev/null; do
    # Once the city is in its one big file the store's copy is only 8 GB that the last step lacks (28 Dec 2026: the guard stopped two packs there, 50 MB short).
    [[ -n $dropped ]] || ! grep -aq "FinalCopyMac_UFSFiles" $log || { forget; dropped=1 }
    sleep 1; now=$(stat -f %z $log); if (( now == size )); then (( still += 1 )); else still=0; size=$now; fi
    if (( still >= 90 )) && [[ "$(tail -1 $log)" == "Reading oplog from http"* ]]; then
      print "the store gave no answer for 90 seconds, asked again"; stop $(family $me) $me; wait $me 2> /dev/null; return 75
    fi
  done
  wait $me
}
# The packer needs 8 GB. What nobody needs from here on goes first: the compiler's own files, and the city before. The way back is the game in target/app: it stays until the new one has started once; the city itself comes out of git and one load.
rm -rf $root/unreal/Intermediate/Build/Mac/arm64
rm -rf $root/target/city-before
for try in 1 2 3; do answer=0; pack || answer=$?; (( answer == 75 )) || break; done
(( answer == 0 )) || trouble
# Unreal only warns about a paint that does not compile, and ships a grey one in its place.
grep -aq "Failed to compile Material" $log && { grep -a "Failed to compile Material" $log | sort -u | head -5 | cut -c1-300; print "APP FAILED: a paint does not compile, see $log"; exit 1 }
app=$stage/Mac/BakuDrive.app
# The city lies beside the app. Unreal would copy it in, 7 GB twice on the disk; UE_SKIP_STAGEDDATA_SYNC (as a setting of Xcode, for Unreal turns the one in the environment off) stops that and it is moved in here, without the three things Unreal leaves out too.
if [[ -d $app && ! -d $app/Contents/UE/BakuDrive ]]; then
  rm -f $root/target/app.rights; codesign -d --entitlements $root/target/app.rights --xml $app 2>> $log
  mkdir -p $app/Contents/UE
  for f in $stage/Mac/*(DN); do case ${f:t} in Info.plist|Manifest_*|*.app) ;; *) mv $f $app/Contents/UE/ ;; esac; done
  codesign --force --sign - --entitlements $root/target/app.rights $app >> $log 2>&1 || { print "APP FAILED: the system does not take the app, see $log"; exit 1 }
fi
[[ -n $app/Contents/UE/BakuDrive/Content/Paks/BakuDrive-Mac.ucas(#qNLm+1000) ]] || { print "APP FAILED: there is no city in the app, see $log"; exit 1 }
told=
while pgrep -f "$out/BakuDrive.app/Contents/MacOS" > /dev/null; do
  [[ -n $told ]] || { print "The new app is ready and waits until the game is closed."; told=1 }
  sleep 3
done
# Proven before the old one goes.
starts $app || { print "APP FAILED: the new game falls at the start, see $root/target/app-start.log. The old one stays in $out"; exit 1 }
mkdir -p $out; rm -rf $out/BakuDrive.app; mv $app $out/; rm -rf $stage
print "$out/BakuDrive.app, $(du -sh $out/BakuDrive.app | cut -f1)"
# The new game is proven: the city before it can go. The way back is git and one load.
rm -rf $root/target/city-before
print "APP OK"
