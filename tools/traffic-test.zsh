#!/bin/zsh -f
# The other cars: do they drive, keep clear of each other and of the houses, and give way when one runs into them? Two minutes of the game, about one of ours. Ends with TRAFFIC OK.
#   tools/traffic-test.zsh
#   LANES=$PWD/target/city/traffic.bin tools/traffic-test.zsh     with new lanes, without packing the app anew
set -eu
root=${0:A:h:h}; answer=$root/target/traffic-test.txt; log=$root/target/traffic-test.log
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
$game -BakuTraffic -BakuTrafficTest ${LANES:+-BakuLanes=$LANES} -BakuReport=$answer -unattended -nosplash -stdout -FullStdOutLogOutput -nullrhi -nosound -benchmark -fps=${FPS:-60} > $log 2>&1 || true
[[ -f $answer ]] || { print "TRAFFIC FAILED: no answer, see $log"; exit 1 }
cat $answer; grep -q '^TRAFFIC OK' $answer
