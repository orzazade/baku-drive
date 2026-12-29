#!/bin/zsh -f
# A robot rides the motorcycle through the real city: 0 to 100, a bend, a turn into another street, a kerb, a hill, a wall touched and a wall hit, falling and getting up, R, off and on, into the traffic.
# Ends with BIKE OK when every part ran, with BIKE PART OK when only some did. In the packed game as it is, or in another one (APP=target/bike-app/BakuDrive.app, see tools/bike-app.zsh).
#   tools/bike-test.zsh                      no picture, some minutes with the start of the city
#   SHOTS=/some/folder tools/bike-test.zsh   with pictures
#   REAL=1 tools/bike-test.zsh                drawn at full speed as a player has it, with uneven pictures: finds trembling that the even ones hide
#   tools/bike-test.zsh -BakuBikePart=22     only from that part on
#   tools/bike-test.zsh -BakuBikeSpoil=yaw   to see it fail: the nose jumps by itself
set -eu
root=${0:A:h:h}
if [[ -n ${APP:-} ]]; then
  game=($APP/Contents/MacOS/BakuDrive)
  for f in $root/unreal/Source/**/*(.N); do if [[ $f -nt $game[-1] ]]; then print "NOTE: this app is older than the code (${f#$root/}), run tools/bike-app.zsh for the newest"; break; fi; done
  # One game or Unreal at a time on this computer, and never with the disk nearly full.
  while pgrep -f "[U]nrealEditor-Cmd |[M]acOS/BakuDrive" > /dev/null; do [[ -n ${told:-} ]] || print "another Unreal or game runs, this one waits"; told=1; sleep 5; done
  (( $(df -g $root | awk 'NR == 2 { print $4 }') >= 20 )) || { print "BIKE FAILED: less than 20 GB free on the disk"; exit 1 }
else source $root/tools/room.zsh; source $root/tools/game.zsh; fi
answer=$root/target/bike-test.txt; log=$root/target/bike-test.log
extra=(-nullrhi -nosound -benchmark -fps=${FPS:-60})
[[ -z ${SHOTS:-} ]] || { mkdir -p $SHOTS; extra=(-RenderOffScreen -ResX=1280 -ResY=720 -nosound -benchmark -fps=30 -BakuShots=${SHOTS:A}) }
[[ -z ${REAL:-} ]] || extra=(-RenderOffScreen -ResX=1920 -ResY=1080 -nosound)
rm -f $answer
$game -BakuBikeTest -BakuTraffic -BakuPeople -BakuReport=$answer -unattended -nosplash -stdout -FullStdOutLogOutput $extra $@ > $log 2>&1 || true
[[ -f $answer ]] || { print "BIKE FAILED: no answer, see $log"; exit 1 }
cat $answer
grep -qE '^BIKE (PART )?OK' $answer
