#!/bin/zsh -f
# Can the car be driven with keys? Six robots that press keys like people, with quick to slow hands (0.16 to 0.36 s), 4.2 km through Baku,
# and one that measures the car on an empty square. One after the other, three minutes: each needs up to 15 GB of memory. `old` drives Unreal's example car the same way, to compare. Ends with DRIVING OK.
set -eu
root=${0:A:h:h}; tag=ours; extra=()
source $root/tools/room.zsh
[[ ${1:-} == old ]] && { tag=old; extra=(-BakuPlain); EDITOR_GAME=1 }
source $root/tools/game.zsh
go() { local name=$tag-$1; shift; rm -f $root/target/$name.txt
  $game -BakuReport=$root/target/$name.txt -unattended -nosplash -stdout -FullStdOutLogOutput -nullrhi -nosound -benchmark -fps=60 $@ $extra > $root/target/$name.log 2>&1 || true }
go keys -BakuHandling
for late in 0.16 0.20 0.24 0.28 0.32 0.36; do go hands-$late -BakuRobot -BakuHuman -BakuLate=$late; done
cat $root/target/$tag-keys.txt
python3 -I - $root/target/$tag-hands-*.txt <<'P'
import re, sys
def of(what, s): return float(re.search(what, s)[1])
all = [open(f).read() for f in sys.argv[1:]]
km = sum(of(r'drove (\d+)', s) for s in all) / 1000
hits, resets, home = sum(of(r'(\d+) hits', s) for s in all) / km, sum(of(r'(\d+) times R', s) for s in all) / km, sum('DRIVE OK' in s for s in all)
off, pace = sum(of(r'average ([0-9.]+)', s) for s in all) / len(all), km * 3600 / sum(of(r'in (\d+) s', s) for s in all)
print(f"{home} of 6 drivers got there, {hits:.2f} hits and {resets:.2f} times R a kilometre, {off:.2f} m off the line, {pace:.0f} km/h")
good = home == 6 and len(all) == 6 and hits < 1.0 and 'HANDLING OK' in open(sys.argv[1].split('-hands-')[0] + '-keys.txt').read()
print('DRIVING OK' if good else 'DRIVING FAILED'); sys.exit(not good)
P
