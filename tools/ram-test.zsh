#!/bin/zsh -f
# A robot drives into house walls on purpose, at a smooth 60 pictures a second and at a poor 12, one after the other (each needs up to 15 GB of memory).
# Ends with RAM OK when the car never got into a house, never hung on a kerb, does not fly back like a ball, R brings it to a road,
# and W A S D work on an Azeri and a Russian keyboard too.   tools/ram-test.zsh [number of walls]
#   RAILS=1 tools/ram-test.zsh 30   the crash rails and middle walls of the big roads instead: the car may not get through or over them
set -eu
root=${0:A:h:h}; walls=${1:-30}
source $root/tools/room.zsh
source $root/tools/game.zsh
for fps in 60 12; do
  rm -f $root/target/ram-$fps.txt
  $game -BakuRam=$walls ${RAILS:+-BakuRails} -BakuHouses=$root/target/city/houses.json -BakuReport=$root/target/ram-$fps.txt -unattended -nosplash -stdout \
    -nullrhi -nosound -benchmark -fps=$fps > $root/target/ram-$fps.log 2>&1 || true
done
bad=0
for fps in 60 12; do
  [[ -f $root/target/ram-$fps.txt ]] || { print "RAM FAILED at $fps pictures a second: no answer, see target/ram-$fps.log"; bad=1; continue }
  print "at $fps pictures a second:"; cat $root/target/ram-$fps.txt
  grep -q '^RAM OK' $root/target/ram-$fps.txt || bad=1
done
exit $bad
