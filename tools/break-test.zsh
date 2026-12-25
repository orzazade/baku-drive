#!/bin/zsh -f
# Do trees, lamps, signs and benches give way? The car drives into nine of them. Ends with BREAK OK.
#   tools/break-test.zsh            no picture, half a minute
#   tools/break-test.zsh pictures   four pictures of each hit in target/break
set -eu
root=${0:A:h:h}; answer=$root/target/break-test.txt; log=$root/target/break-test.log
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
if [[ ${1:-} == pictures ]]; then mkdir -p $root/target/break; rm -f $root/target/break/*.png(N); extra=(-windowed -ResX=1280 -ResY=720 -BakuShots=$root/target/break)
else extra=(-nullrhi -nosound -benchmark -fps=${FPS:-60}); fi
$game -BakuBreakTest -BakuReport=$answer -unattended -nosplash -stdout -FullStdOutLogOutput $extra > $log 2>&1 || true
[[ -f $answer ]] || { print "BREAK FAILED: no answer, see $log"; exit 1 }
cat $answer; grep -q '^BREAK OK' $answer
