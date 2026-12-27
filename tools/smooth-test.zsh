#!/bin/zsh -f
# How smooth the picture is while driving: a robot drives in real time in a window like the player's, and every picture is timed. A picture that takes long feels like a heavy car.
# Nothing else heavy may run beside it. Ends with SMOOTH OK when at most 1 of 100 pictures takes longer than 33 ms and none longer than 100.
#   tools/smooth-test.zsh [1600x900] [km/h] [ride]
set -eu
root=${0:A:h:h}; size=${1:-1600x900}; log=$root/target/smooth.log; answer=$root/target/smooth-drive.txt
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
touch $root/target/smooth.start
$game -BakuRobot -BakuReport=$answer -BakuSpeed=${2:-70} ${3:+-BakuWay=$3} -BakuMetres=${METRES:-1500} -csvCaptureFrames=200000 ${=MORE:--BakuClock=15.5} -unattended -nosplash -windowed -ResX=${size%x*} -ResY=${size#*x} -stdout > $log 2>&1 || true
base="$HOME/Library/Application Support/Epic"; sheet=
for f in "$base"/UnrealEngine/5.8/Saved/Profiling/CSV/*.csv(N) "$base"/BakuDrive/Saved/Profiling/CSV/*.csv(N); do [[ $f -nt $root/target/smooth.start && ( -z $sheet || $f -nt $sheet ) ]] && sheet=$f; done
[[ -n $sheet ]] || { print "SMOOTH FAILED: this run wrote no sheet, see $log"; exit 1 }
[[ -f $answer ]] && head -1 $answer
python3 -I $root/tools/smooth.py $sheet
