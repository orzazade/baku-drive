#!/bin/zsh -f
# Takes pictures of the city from fixed spots, as the game shows them: target/look/*.png. Ends with LOOK OK.
#   tools/look.zsh               all spots of target/city/views.txt (citygen writes it) and tools/views.txt
#   tools/look.zsh nizami air    only these
set -eu
root=${0:A:h:h}; out=$root/target/look; log=$root/target/look.log
source $root/tools/room.zsh
source $root/tools/game.zsh
mkdir -p $out; rm -f $out/*.png(N)
cat $root/target/city/views.txt $root/tools/views.txt > $out/views.txt
if (( $# )); then grep -E "^(${(j:|:)@}) " $out/views.txt > $out/some.txt; mv $out/some.txt $out/views.txt; fi
$game -BakuViews=$out/views.txt -BakuShots=$out -ExecCmds="DisableAllScreenMessages" -unattended -nosplash -nosound -windowed -ResX=1600 -ResY=900 -stdout > $log 2>&1 || true
want=$(wc -l < $out/views.txt); got=($out/*.png(N))
for f in $got; do sips -Z 1400 -s format jpeg $f --out ${f:r}.jpg > /dev/null; done
grep -E 'error X|Failed to compile Material|LogMaterial: (Error|Warning)' $log | sort -u | head -8 || true
print "$#got of ${want// /} pictures in $out"
grep -q "Failed to compile Material" $log && { print "LOOK FAILED: a material does not compile, see $log"; exit 1 }
(( $#got == want )) && print "LOOK OK" || { print "LOOK FAILED, see $log"; exit 1 }
