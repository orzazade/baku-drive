#!/bin/zsh -f
# A robot plays the first mark of the story: Rena, the two men in the lanes, the box, the way out. Ends with STORY OK.
#   tools/story-test.zsh                     no picture, three minutes
#   SHOTS=/some/folder tools/story-test.zsh  with pictures on the way
set -eu
root=${0:A:h:h}; answer=$root/target/story-test.txt; log=$root/target/story-test.log
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
extra=(-nullrhi -nosound -benchmark -fps=${FPS:-60})
[[ -z ${SHOTS:-} ]] || { mkdir -p $SHOTS; extra=(-RenderOffScreen -ResX=1280 -ResY=720 -nosound -benchmark -fps=30 -BakuShots=${SHOTS:A}) }
$game -BakuStoryTest -BakuStory=1 -BakuPeople "-BakuStart=-372 -470 -20 -380 -490" -BakuReport=$answer -unattended -nosplash -stdout -FullStdOutLogOutput $extra > $log 2>&1 || true
[[ -f $answer ]] || { print "STORY FAILED: no answer, see $log"; exit 1 }
cat $answer
grep -q '^STORY OK' $answer
