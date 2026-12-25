#!/bin/zsh -f
# Makes Unreal's store of finished work (Zen) smaller while no Unreal runs: the oldest pieces go until it holds SIZE GB (19 without a number; one city needs about 18).
# It throws away whole hours at once: asked for 18 it went down to 11 (25 Dec 2026), and the next load makes the rest again. Do not go below 19 when a load comes soon.
#   tools/zen-trim.zsh [SIZE]
set -eu
# All clean-ups can be put on hold: then nothing goes.
[[ -f ${0:A:h:h}/target/hold-cleanup ]] && { print "clean-ups are on hold (target/hold-cleanup), nothing done"; exit 0 }
dir="$HOME/Library/Application Support/Epic/UnrealEngine/Common/Zen"; size=$(( ${1:-19} * 1024 ** 3 )); port=8558
# It closes some seconds after the last Unreal has gone.
for i in {1..45}; do pgrep -x zenserver > /dev/null || break; sleep 2; done
pgrep -x zenserver > /dev/null && { print "the store is in use, nothing done"; exit 1 }
# Not while a load or a pack runs: it would start its own store on the same port, find this one, and lose it at the end.
zmodload zsh/system; lock=${0:A:h:h}/target/heavy.lock; : >> $lock
zsystem flock -t 0 $lock 2> /dev/null || { print "another heavy tool runs, nothing done"; exit 1 }
room() { df -g "$dir" | awk 'NR == 2 { print $4 }' }
before=$(room)
"$dir/Install/zenserver" --port $port --data-dir "$dir/Data" --http asio --gc-cache-duration-seconds 1209600 --gc-disksize-softlimit $size --cache-bucket-limit-overwrites --quiet --restrict-content-types \
  --plugins-config "$dir/Install/zen_plugins_v1.json" --no-sentry --security-config-path "$dir/Install/security-config.json" > /dev/null 2>&1 & me=$!
trap 'kill $me 2> /dev/null || true' EXIT
for i in {1..40}; do curl -s -m 1 "http://localhost:$port/health" > /dev/null && break; sleep .5; done
"$dir/Install/zen" gc -u http://localhost:$port -s -d $size > /dev/null
# It answers at once and works on: wait until it says it is idle, a minute at most.
for i in {1..60}; do sleep 1; "$dir/Install/zen" gc-status -u http://localhost:$port 2> /dev/null | grep -qi "idle" && break; done
kill $me; wait $me 2> /dev/null || true; trap - EXIT
print "the store holds $(du -sg "$dir/Data" | cut -f1) GB, free on the disk: $before GB before, $(room) GB now"
