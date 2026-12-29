#!/bin/zsh -f
# Is there a way through the traffic for somebody who drives fast? The maker's own drive of 27 Dec 2026 (mapdata/drives/city-27dec.csv, 14 minutes, often over 110 km/h) is driven once more by
# a ghost that touches nobody, first through the traffic as it was then, then through today's, which moves over for him. Counts the cars he would have run into. Ends with GHOST OK.
#   tools/ghost-test.zsh [<another drive>]
set -eu
root=${0:A:h:h}; drive=${1:-$root/mapdata/drives/city-27dec.csv}
source $root/tools/room.zsh
source $root/tools/game.zsh
typeset -A into; into=(before 0 now 0); long=0
for dice in 5 6 7; do
  for kind in before now; do
    answer=$root/target/ghost-$kind.txt; rm -f $answer; more=(); [[ $kind == before ]] && more=(-BakuOldTraffic)
    $game -BakuTraffic -BakuGhost=$drive -BakuDice=$dice -BakuReport=$answer $more -unattended -nosplash -stdout -FullStdOutLogOutput -nullrhi -nosound -benchmark -fps=60 > $root/target/ghost-$kind.log 2>&1 || true
    [[ -s $answer ]] || { print "GHOST FAILED: no answer, see $root/target/ghost-$kind.log"; exit 1 }
    print -n "evening $dice, $kind: "; cat $answer
    n=$(grep -oE 'into [0-9]+' $answer | tr -dc 0-9); [[ -n $n ]] || { print "GHOST FAILED: no count in the answer '$kind'"; exit 1 }
    (( into[$kind] += n )); [[ $kind == now ]] && (( long += $(grep -oE 'km in [0-9]+' $answer | tr -dc 0-9) ))
  done
done
was=$into[before] is=$into[now]
# The drive is recorded and steers round nobody, so the counts swing with the traffic of the evening: 56 and 65 on two loads of the same streets, 83 and 78 with the traffic that moves over for nobody.
# Three evenings together: at least a sixth fewer than with that traffic, and nobody in the way more often than every eight seconds.
(( was > 0 && is * 6 <= was * 5 && is * 8 <= long )) && print "GHOST OK: $is cars in the way in $long s, $was with the old traffic" || { print "GHOST FAILED: $is cars in the way in $long s, $was with the old traffic; a sixth fewer and one in eight seconds at most are wanted"; exit 1 }
