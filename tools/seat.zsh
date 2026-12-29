#!/bin/zsh -f
# The play seat of Baku Drive: play the real game by single moves. The city stands still between them.
#   tools/seat.zsh start <seat folder>          opens the game as a player finds it. The folder keeps every move and picture
#   tools/seat.zsh do <seat folder> "<moves>"   at most 10 seconds of play. One to four pictures come back
#   tools/seat.zsh look <seat folder>           the picture as it is now
#   tools/seat.zsh quit <seat folder>          after 20 minutes it closes by itself: the next one waits. `start` waits for its turn, so call it in the background
#   tools/seat.zsh help                         how to write moves
# It never takes the mouse, the focus or the saves of whoever sits at the computer. No sound.
root=${0:A:h:h}; what=$1; seat=${2:A}
fail() { print -r -- "$1"; exit 1; }
if [[ $what == help || -z $what ]]; then cat <<'T'
Moves: steps with a comma between them. A step is one or more things joined by +, then a space and the seconds it is held.
  W 2                      hold W for two seconds            F                 press F once
  W+D 3                    both together                     wait 3            do nothing
  mouse:300:-40 0.5        slide the mouse 300 right, 40 up  W+mouse:200:0 2   walk or drive while looking round
  Space  Shift  wheel:up  wheel:down  Escape
  Gamepad: pad:RT 2 (gas)  pad:LT (brake)  pad:A  stick:0:-1 2 (left stick, up is -1)  look:1:0 0.5 (right stick)
At most 10 seconds in one go. Example: seat.zsh do <seat folder> "W 3, W+A 1, wait 1"
T
exit 0; fi
[[ -n $2 ]] || fail "SEAT FAILED: which folder?"
alive() { [[ -f $seat/pid ]] && kill -0 $(<$seat/pid) 2>/dev/null }
# The answer comes as a file; the pictures get small, they are for eyes and not for print.
answer() {
  for i in {1..$1}; do [[ -f $seat/answer.txt ]] && break; alive || fail "SEAT FAILED: the game has closed"; sleep 0.25; done
  [[ -f $seat/answer.txt ]] || fail "SEAT FAILED: no answer from the game"
  local line; for line in ${(f)"$(<$seat/answer.txt)"}; do
    if [[ $line == *.png && -f $line ]]; then sips -s format jpeg -s formatOptions 82 $line --out ${line:r}.jpg > /dev/null 2>&1 && rm -- $line && line=${line:r}.jpg; print -r -- $line > $seat/last; fi
    print -r -- $line; print -r -- "  $line" >> $seat/moves.txt
  done
  rm -- $seat/answer.txt
}
case $what in
start)
  [[ -e $seat ]] && fail "SEAT FAILED: $seat is there already; take a new folder"
  app=${APP:-$root/target/app/BakuDrive.app}/Contents/MacOS/BakuDrive; [[ -x $app ]] || fail "SEAT FAILED: there is no app yet, run tools/app.zsh first"
  (( $(df -g / | tail -1 | awk '{print $4}') >= 20 )) || fail "SEAT FAILED: less than 20 GB free on the disk"
  mkdir -p $seat/pictures || exit 1
  # The turn at the machine is the one of all heavy tools (room.zsh): a game beside a map maker filled the memory and 8 GB of the disk (28 Dec 2026). The one that waits holds
  # it as long as the game is open, twenty minutes at most, for others wait too.
  nohup zsh -f ${0:A} hold $seat > $seat/hold.txt 2>&1 < /dev/null &!
  told=; until [[ -f $seat/pid ]]; do
    /usr/bin/grep -q '^only' $seat/hold.txt 2> /dev/null && fail "SEAT FAILED: $(tail -1 $seat/hold.txt)"
    [[ -n $told ]] || { sleep 2; [[ -f $seat/pid ]] || print "another heavy tool runs, this seat waits for its turn"; told=1 }; sleep 1
  done
  answer 480 ;;
hold)
  need=20; source $root/tools/room.zsh; app=${APP:-$root/target/app/BakuDrive.app}/Contents/MacOS/BakuDrive
  # Unattended keeps its hands off the saves; the switches after it bring back what a player has: people, cars, the clock, the map.
  $app -BakuSeat=$seat -unattended -BakuPeople -BakuTraffic -BakuClock=${CLOCK:-15.5} -BakuShots=$seat/pictures -nosplash -nosound -windowed -ResX=1280 -ResY=720 ${=MORE:-} > $seat/log.txt 2>&1 &
  print $! > $seat/pid.new; mv -- $seat/pid.new $seat/pid
  for i in {1..${MINUTES:-20}}; do for j in {1..30}; do alive || exit 0; sleep 2; done; done
  print "the twenty minutes are over, the seat goes to the next one"; kill $(<$seat/pid) ;;
do)
  alive || fail "SEAT FAILED: the game is not open"
  [[ -n $3 ]] || fail "SEAT FAILED: no move"
  print -r -- "$3" >> $seat/moves.txt; print -r -- "$3" > $seat/move.new; mv -- $seat/move.new $seat/move.txt
  answer 160 ;;
look) [[ -f $seat/last ]] && cat $seat/last || fail "SEAT FAILED: no picture yet" ;;
quit) alive || fail "the game is closed already"; print quit > $seat/move.new; mv -- $seat/move.new $seat/move.txt; answer 80 ;;
*) fail "SEAT FAILED: start, do, look, quit or help" ;;
esac
