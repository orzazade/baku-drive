#!/bin/zsh -f
# What must still be there after a while of playing: the engine, the street and the city are still heard after sixty bangs and doors, and the car feels a wall after every
# change to another one (V, or a car taken from the street). No picture, a minute, with real sound but nearly silent. Ends with KEEP OK.
set -eu
root=${0:A:h:h}
source $root/tools/room.zsh
source $root/tools/game.zsh
answer=$root/target/keep.txt; rm -f $answer
$game -BakuKeepTest -BakuNoRest -BakuReport=$answer -nullrhi -nosplash -stdout -FullStdOutLogOutput > $root/target/keep.log 2>&1 || true
[[ -f $answer ]] || { print "KEEP FAILED: no answer, see $root/target/keep.log"; exit 1 }
cat $answer
/usr/bin/grep -q '^KEEP OK' $answer
