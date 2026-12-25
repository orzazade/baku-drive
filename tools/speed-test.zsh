#!/bin/zsh -f
# How fast the city runs: stands at fixed spots and counts pictures a second and what the graphics chip needs. Nothing else heavy may run beside it. Ends with SPEED OK.
#   tools/speed-test.zsh                      as the game is
#   tools/speed-test.zsh 1920x1080 tries.txt  another window, and once more for each line of the file: "name: setting value; setting value"
#   PARTS=1 tools/speed-test.zsh              also what the chip spends its time on, in milliseconds a picture at each spot
#   SET="StaticMeshComponent.bVisible=False" tools/speed-test.zsh     with something changed in the city, see -BakuSet in BakuPhotographer.cpp
set -eu
root=${0:A:h:h}; out=$root/target/speed; log=$root/target/speed.log; size=${1:-2560x1440}
[[ -n ${PARTS:-} && -n ${2:-} ]] && { print "PARTS counts one way of settings only: leave out the file with tries"; exit 1 }
source $root/tools/room.zsh
source $root/tools/game.zsh
mkdir -p $out; rm -f $out/speed.txt
cat $root/target/city/views.txt $root/tools/views.txt | grep -E "^(${SPOTS:-nizami|neftchilar|flames|roofs|westgate|westair}) " > $out/views.txt
if [[ -n ${2:-} ]]; then cp $2 $out/tries.txt; else : > $out/tries.txt; fi
$game -BakuViews=$out/views.txt -BakuShots=$out -BakuTry=$out/tries.txt ${SET:+-BakuSet="$SET"} -ExecCmds="DisableAllScreenMessages, r.VSync 0, t.MaxFPS 0" \
  ${PARTS:+-csvCaptureFrames=200000} ${PARTS:+-csvGpuStats} -unattended -nosplash -nosound -windowed -ResX=${size%x*} -ResY=${size#*x} -stdout > $log 2>&1 || true
[[ -s $out/speed.txt ]] || { print "SPEED FAILED: no answer, see $log"; exit 1 }
# one line per setting: pictures a second and the chip's milliseconds at each spot, then the middle of all
awk -F'|' 'NF<4 {print; next} !($1 in n) {o[++c]=$1} {n[$1]++; t[$1]=t[$1] sprintf("  %s %.0f (%.0f ms)", $2, $3, $4); s[$1]+=1000/$3} END {for (i=1;i<=c;i++) printf "%-14s %3.0f a second:%s\n", o[i], 1000*n[o[i]]/s[o[i]], t[o[i]]}' $out/speed.txt
if [[ -n ${PARTS:-} ]]; then
  base="$HOME/Library/Application Support/Epic"; sheets=()
  for f in "$base"/UnrealEngine/5.8/Saved/Profiling/CSV/*.csv(N) "$base"/BakuDrive/Saved/Profiling/CSV/*.csv(N); do [[ -z ${sheets:-} || $f -nt $sheets[1] ]] && sheets=($f); done
  [[ -n ${sheets:-} && $sheets[1] -nt $out/views.txt ]] || { print "SPEED FAILED: this run wrote no sheet"; exit 1 }
  python3 -I $root/tools/speed-parts.py $sheets[1] $out/views.txt
fi
print "SPEED OK, window $size"
