"""tools/diary.py [file]: what a drive of the player was like, out of the diary the game writes (BakuDiary-<time>.csv beside its log). Without a file: the newest."""
import csv, glob, os, sys
files = sys.argv[1:] or sorted(glob.glob(os.path.expanduser("~/Library/Logs/BakuDrive/BakuDiary-*.csv")))[-1:]
if not files: sys.exit("no diary yet: drive first")
R = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(files[0])) if None not in r.values()]
if len(R) < 20: sys.exit(f"{files[0]}: only {len(R)} lines")
mean = lambda v: sum(v) / len(v) if v else 0.0
drive = [r for r in R if r["kmh"] > 5]
print(f"{os.path.basename(files[0])}: {R[-1]['s'] / 60:.1f} minutes, {len(drive) / 600:.1f} of them driving, {sum(r['kmh'] for r in R) / 36000:.1f} km")
print(f"pictures: {1000 / mean([r['ms'] for r in drive]):.0f} a second, {100 * sum(r['worst_ms'] > 50 for r in drive) / max(1, len(drive)):.1f} of 100 lines with one over 50 ms, the longest {max(r['worst_ms'] for r in R):.0f}")
print(f"crashes {R[-1]['crashes']:.0f}, things broken {R[-1]['broken']:.0f}, under 3 wheels on the ground {100 * sum(r['down'] < 3 for r in drive) / max(1, len(drive)):.1f} of 100 lines")
print("a steering key held for 0.3 s or more, no Space, by speed (km/h): how fast the nose and the way come round, degrees a second")
held = 0; turns = {}
for a in R:
    held = held + 1 if abs(a["key"]) > 0.9 else 0
    if held >= 4 and not a["hand"] and a["drift"] < 0.1 and a["kmh"] > 10: turns.setdefault(int(a["kmh"] // 20) * 20, []).append(a)
for v in sorted(turns): print(f"  {v:3d} to {v + 20:3d}: nose {mean([abs(r['turn']) for r in turns[v]]):4.0f}, way {mean([abs(r['way']) for r in turns[v]]):4.0f}, {len(turns[v]) / 10:.1f} s, under 3 wheels down {100 * sum(r['down'] < 3 for r in turns[v]) / len(turns[v]):.0f}%")
slide = [r for r in R if r["drift"] > 0.5]
if slide: print(f"drifts: {len(slide) / 10:.1f} s, at {mean([r['kmh'] for r in slide]):.0f} km/h, across by {mean([abs(r['slide']) for r in slide]):.0f} degrees, the way comes round {mean([abs(r['way']) for r in slide]):.0f} degrees a second")
print(f"hands: steering {100 * sum(abs(r['key']) > .1 for r in drive) / max(1, len(drive)):.0f}% of the time, full gas {100 * sum(r['gas'] > .9 for r in drive) / max(1, len(drive)):.0f}%, brake {100 * sum(r['brake'] > .1 for r in drive) / max(1, len(drive)):.0f}%, camera height set to {R[-1]['height']:.0f}")
