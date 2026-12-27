#!/bin/zsh -f
# A robot drives through Baku with gas, brake and wheel. Ends with DRIVE OK, or says where and why it failed.
#   tools/drive-test.zsh            the whole way from Flame Towers to 28 May, no picture, as fast as the computer can
#   tools/drive-test.zsh north      from 28 May to West Town and through the barrier into its yard
#   tools/drive-test.zsh airport    from 28 May over the airport road to the door of Terminal 1
#   tools/drive-test.zsh pictures   the first 600 m in real time, with pictures in target/drive
set -eu
root=${0:A:h:h}; answer=$root/target/drive-test.txt; log=$root/target/drive-test.log
source $root/tools/room.zsh
source $root/tools/game.zsh
rm -f $answer
if [[ ${1:-} == pictures ]]; then
  mkdir -p $root/target/drive; rm -f $root/target/drive/*.(png|jpg)(N)
  extra=(-windowed -ResX=1280 -ResY=720 -BakuShots=$root/target/drive -BakuMetres=600)
else
  extra=(-nullrhi -nosound -benchmark -fps=60)
  [[ ${1:-} == (north|airport) ]] && extra+=(-BakuWay=${1}_drive)
fi
$game -BakuRobot -BakuReport=$answer -unattended -nosplash -stdout $extra > $log 2>&1 || true
[[ -f $answer ]] || { print "DRIVE FAILED: no answer, see $log"; exit 1 }
cat $answer
grep -q '^DRIVE OK' $answer || grep -o 'Robot: .*' $log | tail -3
grep -q '^DRIVE OK' $answer
