#!/bin/zsh -f
# R means "again": is the car back on the same street, the same way round, a few seconds before, and does R once more go further back? On the way it drives up İstiqlaliyyət and asks where the
# camera looks: along the street or down on the roof. Half a minute. Ends with AGAIN OK.
#   tools/again-test.zsh
set -eu
root=${0:A:h:h}; answer=$root/target/again.txt; log=$root/target/again.log
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
$game -BakuAgainTest "-BakuStart=-1017.0 -748.8 10.2 -1085.2 -886.8" -BakuReport=$answer -BakuEyeLog -unattended -nosplash -stdout -FullStdOutLogOutput -nullrhi -nosound -benchmark -fps=60 > $log 2>&1 || true
[[ -s $answer ]] || { print "AGAIN FAILED: no answer, see $log"; exit 1 }
cat $answer; tail -1 $answer | grep -q '^AGAIN OK'
