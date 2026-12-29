#!/bin/zsh -f
# Does one find the way into the metro from the street? Every way in needs its red M, seen from at least 60 % of the lanes 75 to 105 m away with a building of ours before it in at most 10 %, and who walks straight to it finds a gate that opens. In the finished app
# with the city, no pictures. Ends with METRO SIGNS OK. What lies behind the gates: tools/metro-ways.zsh.
#   tools/metro-signs.zsh ["-BakuMetroFrom=28 May,Sahil"] [more words for the game]
set -eu
root=${0:A:h:h}; name=metro-signs${NAME:+-$NAME}; report=$root/target/$name.txt; log=$root/target/$name.log; rm -f $report
source $root/tools/room.zsh
source $root/tools/game.zsh
$game -nullrhi -nosound -benchmark -fps=30 -unattended -nosplash -BakuMetroSigns -BakuReport=$report "$@" > $log 2>&1 || true
[[ -f $report ]] || { grep -aE "Fatal|Assert|Error:" $log | head -8 | cut -c1-240; print "METRO SIGNS FAILED: no report, see $log"; exit 1 }
cat $report; tail -1 $report | grep -q "^METRO SIGNS OK"
