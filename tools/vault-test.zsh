#!/bin/zsh -f
# Does Space take him over a bench and walls and up onto a platform with Epic's moves, and does a wall that is too high stay one? Ends with VAULT OK.
#   SHOTS=/some/folder tools/vault-test.zsh  with pictures of every move
set -eu
root=${0:A:h:h}; answer=$root/target/vault-test.txt; log=$root/target/vault-test.log
source $root/tools/room.zsh
source $root/tools/game.zsh
extra=(-nullrhi -nosound -benchmark -fps=60)
[[ -z ${SHOTS:-} ]] || { mkdir -p $SHOTS; extra=(-RenderOffScreen -ResX=1280 -ResY=720 -nosound -benchmark -fps=30 -BakuShots=$SHOTS) }
rm -f $answer
$game -BakuVaultTest -BakuEmpty -BakuReport=$answer $extra -unattended -nosplash -stdout -FullStdOutLogOutput > $log 2>&1 || true
[[ -f $answer ]] || { print "VAULT FAILED: no answer, see $log"; exit 1 }
cat $answer; grep -q '^VAULT OK' $answer
