#!/bin/zsh -f
# Are there people on the pavements, on the ground and not in walls, and does nobody get run over? Then with traffic: do they cross the streets, and do the cars wait? Ends with PEOPLE OK.
#   tools/people-test.zsh                     no picture, two minutes
#   SHOTS=/some/folder tools/people-test.zsh  with a picture of every place
set -eu
root=${0:A:h:h}; answer=$root/target/people-test.txt; log=$root/target/people-test.log
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
extra=(-nullrhi -nosound -benchmark -fps=${FPS:-60})
[[ -z ${SHOTS:-} ]] || { mkdir -p $SHOTS; extra=(-RenderOffScreen -ResX=1280 -ResY=720 -nosound -benchmark -fps=30 -BakuShots=$SHOTS) }
$game -BakuPeopleTest -BakuPeople -BakuReport=$answer -unattended -nosplash -stdout -FullStdOutLogOutput $extra > $log 2>&1 || true
[[ -f $answer ]] || { print "PEOPLE FAILED: no answer, see $log"; exit 1 }
# The crossings, with traffic.
cross=$root/target/people-cross.txt; rm -f $cross
$game -BakuPeopleTest -BakuPeople -BakuTraffic -BakuReport=$cross -unattended -nosplash -stdout -FullStdOutLogOutput $extra > ${log:r}-cross.log 2>&1 || true
cat $answer; [[ -f $cross ]] || { print "PEOPLE FAILED: no answer about the crossings, see ${log:r}-cross.log"; exit 1 }
print "Over the streets:"; cat $cross
grep -q '^PEOPLE OK' $answer && grep -q '^PEOPLE OK' $cross
