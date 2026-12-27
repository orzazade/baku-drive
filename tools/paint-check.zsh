#!/bin/zsh -f
# Do the paints compile for this computer? A minute, instead of finding out at the end of a pack. Ends with PAINTS OK.
#   tools/paint-check.zsh                     all paints of the city: of every kit and of its grounds
#   tools/paint-check.zsh /Game/People        only what lies there
#   PROJECT=target/workshop tools/paint-check.zsh   of a load that is not in the game yet
set -eu; setopt extendedglob
root=${0:A:h:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; project=${${PROJECT:-$root/unreal}:A}; log=$root/target/paint-check.log; out=$root/target/tmp/paints
# Inside the load or the pack the turn and the room are theirs.
[[ -n ${BAKU_TURN:-} ]] || source $root/tools/room.zsh
where=($@); (( $# )) || for k in $project/Content/City/Kits/*~*Hit(/N:t); do where+=(/Game/City/Kits/$k); done
# Only the paints: a material's file is small, a picture's or a shape's is not.
list=(); for w in $where; do for f in $project/Content/${w#/Game/}/(M*|CarShade|Kit_*|Own_*).uasset(.N); do list+=(/Game/${${f#$project/Content/}:r}); done; done
(( $# )) || for f in $project/Content/City/M_*.uasset(.N); do list+=(/Game/City/${f:t:r}); done
(( $#list )) || { print "PAINTS FAILED: there are none in $where"; exit 1 }
# Unreal takes some 16,000 letters in one command and dies without a word when there are more: so many paints at a time. One after the other, they share a store.
parts=(); one=; for p in $list; do (( ${#one} + ${#p} < 14000 )) || { parts+=($one); one= }; one+=${one:++}$p; done; parts+=($one)
rm -f $root/target/paint-check.<->.log(N)
# Unreal keeps finished paints with a small server of its own (zenserver). Once that stopped answering, and the check waited 15 minutes for one paint (27 Dec 2026). So: no
# new paint for three minutes means stuck; both are stopped, and the part runs once more. A second time it fails.
look() {
  local p was= now= still=0 server
  $ue/Engine/Binaries/Mac/UnrealEditor-Cmd $project/BakuDrive.uproject -run=Cook -TargetPlatform=Mac -OutputDir=$out -Package=$parts[$1] -CookSinglePackageNoRefs -unattended -nosplash -nullrhi -stdout > ${log:r}.$1.log 2>&1 & p=$!
  while kill -0 $p 2> /dev/null; do
    sleep 1; now=$(grep -ao "Cooked packages [0-9]*" ${log:r}.$1.log 2> /dev/null | tail -1) || true
    if [[ $now == $was ]]; then (( ++still )); else was=$now; still=0; fi
    if (( still > ${STUCK:-180} )); then
      kill -9 $p 2> /dev/null || true; wait $p 2> /dev/null || true
      # The server belongs to all of Unreal on this computer: only when nobody else uses it.
      if ! pgrep -x "UnrealEditor|UnrealEditor-Cmd" > /dev/null; then for server in $(pgrep -x zenserver || true); do kill -9 $server 2> /dev/null || true; done; fi
      return 1
    fi
  done
  wait $p || true
}
for n in {1..$#parts}; do look $n || { print "paints, part $n: Unreal was stuck, once more"; look $n } || { print "PAINTS FAILED: stuck twice, see ${log:r}.$n.log"; exit 1 }; done
logs=(${log:r}.{1..$#parts}.log)
bad=(${(fu)"$(grep -haoE 'Failed to compile Material [^ ]*' $logs | sed 's/.*Material //')"})
(( $#bad == 0 )) || { print "PAINTS FAILED, see ${log:r}.*.log:"; print -l $bad; grep -haE "error:|Unhandled FP64" $logs | sort -u | head -5 | cut -c1-200; exit 1 }
# Unreal writes how far it is all the time; only the last line of a whole run says that it looked at everything.
for l in $logs; do grep -aq "Success - 0 error" $l || { print "PAINTS FAILED: it did not get to the end, see $l"; exit 1 }; done
print "PAINTS OK, $#list of them"
