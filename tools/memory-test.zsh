#!/bin/zsh -f
# Does the finished app hold on to what it has seen? It looks at far apart places all over the city, one after the other, and every 4 seconds its memory,
# its graphics memory and the swap of the computer are written down (target/memory.csv). MEMORY OK and exit 0: never more than LIMIT GB, no more in the last third
# than in the middle one by over 1 GB, all pictures taken, no fault of the graphics card.
# With `drive` in place of the views file the robot drives 25 km to the airport in a window instead, some 25 minutes: the same rules, and it has to arrive.
#   tools/memory-test.zsh [views file | drive] [LIMIT]
set -u
root=${0:A:h:h}; source $root/tools/room.zsh
views=${1:-$root/tools/memory-views.txt}; [[ $views == drive ]] && way=drive || way=; limit=${2:-24}; out=$root/target/memory; mkdir -p $out; rm -f $out/*.png(N) $root/target/memory.csv
app=$root/target/app/BakuDrive.app/Contents/MacOS/BakuDrive
rm -f $out/drive.txt
if [[ -n $way ]]; then what=(-BakuRobot -BakuWay=airport_drive -BakuReport=$out/drive.txt); views=/dev/null; else what=(-BakuViews=${views:A} -BakuShots=$out); fi
$app $what -ExecCmds="DisableAllScreenMessages${MORE:+,$MORE}" -unattended -nosplash -nosound -windowed -ResX=${RX:-1600} -ResY=${RY:-900} ${=ARGS:-} > $out/log.txt 2>&1 &
pid=$!; start=$SECONDS
print "second,places,memory_mb,graphics_mb,swap_mb,free_mb" > $root/target/memory.csv
while kill -0 $pid 2> /dev/null; do
  sleep 4
  read all card <<< $(footprint -p $pid -f bytes 2> /dev/null | awk '/phys_footprint:/ { f = $2 } /IOAccelerator|IOSurface|graphics/ { g += $1 } END { print int(f / 1048576), int(g / 1048576) }')
  (( ${all:-0} )) || continue
  print "$(( SECONDS - start )),$(ls $out/*.png(N) | wc -l | tr -d ' '),$all,$card,$(sysctl -n vm.swapusage | awk '{ print int($6) }'),$(df -m $root | awk 'NR == 2 { print $4 }')" >> $root/target/memory.csv
done
wait $pid; code=$?
python3 - $root/target/memory.csv $(wc -l < $views) $limit $code $(grep -c "PageFault\|GPU Address Fault" $out/log.txt) "${way:+$(grep -h "^DRIVE" $out/drive.txt 2> /dev/null), $(head -1 $out/drive.txt 2> /dev/null)}" <<'P'
import csv, sys
R = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(open(sys.argv[1]))]; want, limit, code, fault, drive = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
if len(R) < 6: sys.exit("MEMORY FAILED: the app did not run long enough to say anything")
G = lambda v: f"{v / 1024:.1f}"; n = len(R)
part = lambda a, b, k: max(r[k] for r in R[int(n * a):max(int(n * b), int(n * a) + 1)])
most = part(0, 1, "memory_mb"); grew = part(.67, 1, "memory_mb") - part(.33, .67, "memory_mb")
print((drive or f"{R[-1]['places']} of {want} places") + f" in {R[-1]['second']} s; memory of the three thirds: " + ", ".join(G(part(a, b, 'memory_mb')) for a, b in ((0, .33), (.33, .67), (.67, 1))) + f" GB; graphics at most {G(part(0, 1, 'graphics_mb'))} GB; swap {G(R[0]['swap_mb'])} to {G(part(0, 1, 'swap_mb'))} GB; least room on the disk {G(min(r['free_mb'] for r in R))} GB")
bad = [t for t, no in ((f"{G(most)} GB of memory, {limit:g} are allowed", most > limit * 1024), (f"it still grows: {G(grew)} GB more at the end", grew > 1024), ("a fault of the graphics card", fault), (f"only {R[-1]['places']} of {want} places", not drive and R[-1]['places'] < want - 1), ("the robot did not arrive", drive and not drive.startswith("DRIVE OK")), (f"the app ended with {code}", code)) if no]
print("MEMORY FAILED: " + "; ".join(bad) if bad else "MEMORY OK"); sys.exit(bool(bad))
P
