#!/bin/zsh -f
# Do parked cars slide away when they are hit, without throwing the player back? Ends with PARK OK.
#   tools/park-test.zsh            no picture, half a minute
set -eu
root=${0:A:h:h}; answer=$root/target/park-test.txt; log=$root/target/park-test.log
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
extra=(-nullrhi -nosound -benchmark -fps=${FPS:-60})
$game -BakuParkTest -BakuReport=$answer -unattended -nosplash -stdout -FullStdOutLogOutput $extra > $log 2>&1 || true
[[ -f $answer ]] || { print "PARK FAILED: no answer, see $log"; exit 1 }
cat $answer; grep -q '^PARK OK' $answer
