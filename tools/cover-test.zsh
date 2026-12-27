#!/bin/zsh -f
# Does the game keep its memory when another window covers it? It opens in a corner of the main screen and in front, as for a player, waits until the city is there, then a
# plain window of another program (tools/cover.swift) lies over it for LONG seconds. COVER OK and exit 0: the memory grew by less than 0.5 GB meanwhile.
# It has to be in front first: a game that is hidden from its start on never draws a picture into its window, and the fault does not show.
# Unreal 5.8.4 on the computer keeps every picture it draws for a covered window; `BakuRest.cpp` lets the game rest instead.
#   tools/cover-test.zsh [LONG]                 with MORE=-BakuNoRest it must fail: that is the fault itself
set -u
root=${0:A:h:h}; app=${APP:-$root/target/app/BakuDrive.app}; long=${1:-40}; log=$root/target/cover-test.log
source $root/tools/room.zsh
[[ -z $(pgrep -f "BakuDrive.app/Contents/MacOS/BakuDrive") ]] || { print "COVER FAILED: a game is open already"; exit 1 }
[[ $root/target/cover -nt $root/tools/cover.swift ]] || swiftc -O -o $root/target/cover $root/tools/cover.swift || { print "COVER FAILED: no window to cover it with"; exit 1 }
open -n $app --args -windowed -ResX=1280 -ResY=720 -WinX=40 -WinY=80 -BakuNoDiary -abslog=$log ${=MORE:-}
sleep 3; pid=$(pgrep -f "BakuDrive.app/Contents/MacOS/BakuDrive" | head -1); [[ -n $pid ]] || { print "COVER FAILED: it did not start"; exit 1 }
held() { footprint -p $pid -f bytes 2> /dev/null | awk '/phys_footprint:/ { print int($2 / 1048576); exit }' }
sleep ${WARM:-25}; kill -0 $pid 2> /dev/null || { print "COVER FAILED: the game fell at its start"; exit 1 }
first=$(held); most=$first; row=$first
$root/target/cover $((long + 30)) 0 30 1400 900 & lid=$!
for (( s = 0; s < long; s += 5 )); do sleep 5; now=$(held); row+=" ${now:-0}"; (( ${now:-0} > most )) && most=$now; (( most > first + 6000 )) && break; done
kill $lid 2> /dev/null
kill $pid 2> /dev/null; for i in {1..20}; do kill -0 $pid 2> /dev/null || break; sleep 0.5; done; kill -0 $pid 2> /dev/null && kill -9 $pid
print "covered for $s s, MB: $row"
(( ${first:-0} > 500 && most - first < 512 )) && print "COVER OK" || { print "COVER FAILED"; exit 1 }
