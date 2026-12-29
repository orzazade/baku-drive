#!/bin/zsh -f
# The robot of tools/metro-test.zsh goes down and up in every station that is built, on the empty map, two rides at a time. Ends with METRO RIDES OK. Run it when stations were added.
set -eu
root=${0:A:h:h}
if [[ ${1:-} == one ]]; then
  out=$root/target/metro/ride-$2.txt
  STAGE=1 NAME=$2 $root/tools/metro-test.zsh "-BakuMetroFrom=$3" "-BakuMetroTo=$4" > $out 2>&1 && print "ok     $3 > $4" || { print "WRONG  $3 > $4"; grep -E "WRONG|FAILED|STOPPED" $out | sed 's/^/       /' | cut -c1-220; exit 1 }
  exit 0
fi
source $root/tools/room.zsh
# Every built station once as the first and once as the last, with as few rides as it takes one after the other: neighbours on a service.
python3 - $root/unreal/Content/Metro/Data/metro.json > $root/target/metro/rides.txt <<'P'
import json, sys
m = json.load(open(sys.argv[1])); st = m["stations"]; built = {k for k, s in enumerate(st) if s["built"] and not s["open"]}
legs = {(a["station"], b["station"]) for s in m["services"] for a, b in zip(s["stops"], s["stops"][1:]) if a["station"] != b["station"] and not st[a["station"]]["open"] and not st[b["station"]]["open"]}
down, up, out = set(built), set(built), []
while down or up:
    best = max(sorted(legs), key=lambda l: (l[0] in down) + (l[1] in up)); assert (best[0] in down) + (best[1] in up), f"no ride reaches {[st[k]['name'] for k in down | up]}"
    out.append(best); legs.discard(best); down.discard(best[0]); up.discard(best[1])
for i, (a, b) in enumerate(out): print(i, st[a]["name"], st[b]["name"], sep="\n")
P
tr '\n' '\0' < $root/target/metro/rides.txt | xargs -0 -n 3 -P 2 $0 one && print "METRO RIDES OK: $(( $(wc -l < $root/target/metro/rides.txt) / 3 )) rides" || { print "METRO RIDES WRONG"; exit 1 }
