#!/bin/zsh -f
# His father's ways: does the clock begin at the line, does the one ahead keep his time, does the faster one win and is the drive kept for next time? A carried car, not a driven one. Two minutes.
# Ends with RUNS OK.
#   tools/runs-test.zsh
set -eu
root=${0:A:h:h}; answer=$root/target/runs.txt; log=$root/target/runs.log
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
# A bend of its own on İstiqlaliyyət, with a name nobody has, so that no kept drive of the player is touched.
print -r -- '{"runs":[{"id":"test-way-'$$'","name":"Test","time":24,"line":[[-1017.0,-748.8,10.2],[-1050.8,-817.2,16.9],[-1085.2,-886.8,23.9],[-1110,-930,28],[-1140,-970,33],[-1180,-1005,38],[-1230,-1030,43]]},{"id":"test-foot-'$$'","name":"Test on foot","by":"foot","time":16,"line":[[-514,-221,-8.5],[-516,-211,-8.6],[-518,-201,-8.7],[-520,-191,-8.8],[-522,-181,-8.9],[-524,-171,-9.0]]}]}' > $root/target/runs-try.json
$game -BakuRunsTest -BakuBike -BakuRuns=$root/target/runs-try.json "-BakuStart=-1017.0 -748.8 10.2 -1085.2 -886.8" -BakuReport=$answer -unattended -nosplash -stdout -FullStdOutLogOutput -nullrhi -nosound -benchmark -fps=60 > $log 2>&1 || true
[[ -s $answer ]] || { print "RUNS FAILED: no answer, see $log"; exit 1 }
cat $answer; tail -1 $answer | grep -q '^RUNS OK'
