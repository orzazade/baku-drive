# Read by the heavy tools (source it, $root is set).
# One heavy tool at a time: the next one waits here for its turn. A tool that calls another one keeps its turn.
if [[ -z ${BAKU_TURN:-} ]]; then
  zmodload zsh/system zsh/datetime; mkdir -p $root/target; : >> $root/target/heavy.lock
  # First come, first served. The lock alone gives the turn to anybody: on 28 Dec 2026 a map waited 40 minutes while two play seats took turns. Everyone who waits has a paper in target/heavy.line
  # of the first checkout (the lock of the others points there), named by the time it came; whoever has the oldest goes. The paper of one that is gone is thrown away. BAKU_SHORT=1, for what is over in five minutes: before the long ones.
  line=${${:-$root/target/heavy.lock}:A:h}/heavy.line; mkdir -p $line; paper=$line/${${BAKU_SHORT:+0}:-1}-${(l:15::0:)${$(( EPOCHREALTIME * 1000 ))%.*}}-$$; print -r -- ${ZSH_ARGZERO:t} > $paper
  first() { local t; for t in $line/*(N); do [[ $t == $paper ]] && return 0; kill -0 ${t##*-} 2> /dev/null && return 1; rm -f $t; done; return 0 }
  told=
  until first && zsystem flock -t 0 $root/target/heavy.lock 2> /dev/null; do [[ -n $told ]] || print "another heavy tool runs, this one waits for its turn"; told=1; sleep 1; done
  rm -f $paper
  # The lock is gone when a tool was stopped, but its Unreal, or the app it tested, may still be there and take 20 GB.
  told=
  while pgrep -f "UnrealEditor-Cmd $root/|BakuDrive.app/Contents/MacOS/BakuDrive -Baku" > /dev/null; do [[ -n $told ]] || print "an Unreal of a stopped tool still runs, waiting for it"; told=1; sleep 3; done
  export BAKU_TURN=1
fi
# What the tool itself can put away, now that nobody else is at work.
(( ! $+functions[make_room] )) || make_room
# Below 25 GB free on the disk nothing heavy starts (`need` when a tool takes more itself): when memory runs out, the system writes it to the same disk, 30 GB in a minute.
free=$(df -g $root | awk 'NR == 2 { print $4 }')
(( free >= ${need:-25} )) || { print "only $free GB free on the disk, ${need:-25} are needed: make room first"; exit 1 }
# While a heavy tool runs a guard looks every 3 seconds: below 14 GB free on the disk, or when the map maker holds more than 30 GB of
# memory or all of the tool more than 38 (the system writes what does not fit to the same disk), it stops the tool and everything the tool started. Nothing else is touched. The least room and the
# most memory of the last run stay in target/guard.txt. (25 Dec 2026: a run of 190 pictures took 24 GB of the disk in 7 minutes.)
# The tool `$1` and all that came from it, without the guard: MB of memory, those of the map maker, the numbers of the processes.
family() { ps -axo pid=,ppid=,rss=,comm= | awk -v top=$1 -v me=$guard_pid '{ up[$1] = $2; mem[$1] = $3; if ($4 ~ /\/citygen$/) map[$1] = 1 } END { for (p in up) { q = p; d = 0; while (q != top && q != me && q in up && q > 1 && d < 40) { q = up[q]; d++ } if (q == top && p != me) { sum += mem[p]; s = s " " p; if (p in map) city += mem[p] } } print int(sum / 1024) " " int(city / 1024) s }' }
guard() {
  local top=$1 name=$2 out=$root/target/guard.txt least=999999 most=0 free why; local -a held
  while kill -0 $top 2> /dev/null; do
    free=$(df -m $root | awk 'NR == 2 { print $4 }')
    held=($(family $top))
    (( free < least )) && least=$free; (( held[1] > most )) && most=$held[1]
    print "$name: least room $least MB, most memory $most MB, $(date +%T)" > $out
    why=
    (( free < ${BAKU_LEAST:-14336} )) && why="only $free MB free on the disk"
    (( held[1] > ${BAKU_MOST:-38912} )) && why="the tool holds $held[1] MB of memory"
    (( held[2] > 30720 )) && why="the map maker holds $held[2] MB of memory"
    if [[ -n $why ]]; then
      print "GUARD: $why, $name is stopped" | tee -a $out >&2
      # Held still first, so that nothing new starts and gets away.
      kill -STOP $held[3,-1] 2> /dev/null; held=($(family $top))
      kill -TERM $held[3,-1] 2> /dev/null; kill -CONT $held[3,-1] 2> /dev/null; sleep 4; kill -KILL $held[3,-1] 2> /dev/null
      return
    fi
    sleep 3
  done
}
if [[ -z ${BAKU_GUARD:-} ]]; then
  export BAKU_GUARD=1
  () { zmodload zsh/system; local top=$$; ( guard_pid=$sysparams[pid]; guard $top ${ZSH_ARGZERO:t} ) &! }
fi
