#!/bin/zsh -f
# Can the player get out, walk, take parked cars of a dozen kinds, drive them, leave them and find the own car again, does R put the car on the street and never on another car,
# and can he take a car with somebody in it out of the traffic? Ends with WALK OK.
#   tools/walk-test.zsh                     no picture, a minute
#   SHOTS=/some/folder tools/walk-test.zsh  with pictures of every step
set -eu
root=${0:A:h:h}
source $root/tools/room.zsh
source $root/tools/game.zsh
extra=(-nullrhi -nosound -benchmark -fps=${FPS:-60})
[[ -z ${SHOTS:-} ]] || { mkdir -p $SHOTS; extra=(-RenderOffScreen -ResX=1280 -ResY=720 -nosound -benchmark -fps=30 -BakuShots=$SHOTS) }
good=0
for part in walk-test walk-test-traffic; do
  answer=$root/target/$part.txt; log=$root/target/$part.log
  # Cars stand only in car parks: the one of the airport has 17 kinds.
  street=("-BakuStart=17712 10230 -3.8 17720 10230")
  [[ $part == walk-test ]] || { street=(-BakuTraffic -BakuPeople); print "in the traffic:" }
  rm -f $answer
  $game -BakuWalkTest "${street[@]}" -BakuReport=$answer -unattended -nosplash -stdout -FullStdOutLogOutput $extra > $log 2>&1 || true
  [[ -f $answer ]] || { print "WALK FAILED: no answer, see $log"; exit 1 }
  grep -v '^WALK' $answer || true
  # Without a street the second part would only repeat the first.
  [[ $part == walk-test ]] || grep -q 'out of the traffic' $answer || { print "WALK FAILED: no traffic"; exit 1 }
  # With Epic's walking on the disk the packed player has to walk Epic's way: a walker that got lost would go unseen, for the old one takes his place.
  [[ ! -f $root/unreal/Content/Walking/BP_Walker.uasset ]] || grep -q "good  he moves as Epic's player does" $answer || { print "WALK FAILED: Epic's walking is on the disk and not in the game, run tools/walking.zsh and pack again"; exit 1 }
  grep -q '^WALK OK' $answer && good=$((good + 1)) || true
done
[[ $good == 2 ]] && print "WALK OK" || { print "WALK FAILED"; exit 1 }
