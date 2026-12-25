"""tools/smooth.py sheet.csv: how long every picture of a drive took, and what the long ones waited for. Called by tools/smooth-test.zsh"""
import csv, sys
csv.field_size_limit(10 ** 9)
rows = list(csv.reader(open(sys.argv[1], errors="replace")))
head = rows[0]; last = next((r for r in rows[1:] if r and r[0] == "FrameTime"), None)
at = {n: i for i, n in enumerate(head)}
def col(name):
    i = at.get(name); out = []
    if i is None: return []
    for r in body:
        try: out.append(float(r[i]))
        except (ValueError, IndexError): out.append(0.0)
    return out
body = [r for r in rows[1:] if len(r) > at["FrameTime"] and r[at["FrameTime"]].replace(".", "", 1).isdigit()]
time = col("FrameTime")
# The first picture is the whole start of the game, then the physics wakes up and the robot plans its way for a second: that is not the drive.
skip, sum_ = 0, 0.0
while skip < len(time) and sum_ < 24000: sum_ += time[skip]; skip += 1
body = body[skip:]; time = col("FrameTime")
if len(time) < 300: print(f"SMOOTH FAILED: only {len(time)} pictures"); sys.exit(1)
order = sorted(time); part = lambda p: order[min(len(order) - 1, int(len(order) * p))]
long, very = sum(t > 33 for t in time), sum(t > 100 for t in time)
print(f"{len(time)} pictures in {sum(time) / 1000:.0f} s, {1000 * len(time) / sum(time):.0f} a second; half take under {part(.5):.0f} ms, 95 of 100 under {part(.95):.0f}, 99 of 100 under {part(.99):.0f}, the longest {order[-1]:.0f}")
print(f"longer than 33 ms: {long} ({100 * long / len(time):.1f} of 100), longer than 50: {sum(t > 50 for t in time)}, longer than 100: {very}")
main = {n: col(n) for n in ("GameThreadTime", "RenderThreadTime", "RHIThreadTime", "GPUTime") if n in at}
def mean(v, pick): v = [x for x, p in zip(v, pick) if p]; return sum(v) / max(1, len(v))
usual = [t <= part(.5) for t in time]; slow = [t > max(33, part(.95)) for t in time]
print("ms a picture, usual / slow ones: " + ", ".join(f"{n.replace('Time', '')} {mean(v, usual):.1f} / {mean(v, slow):.1f}" for n, v in main.items()))
# Which counters grow most in the slow pictures.
grow = []
for n in head:
    if n in main or n == "FrameTime" or not n or n.startswith("["): continue
    v = col(n)
    if max(v, default=0) <= 0: continue
    grow.append((mean(v, slow) - mean(v, usual), n))
if any(slow): print("more in the slow ones: " + ", ".join(f"{n} +{d:.1f}" for d, n in sorted((g for g in grow if g[1].startswith(("Exclusive", "Ticks", "GPU/", "FileIO", "Shader"))), reverse=True)[:10]))
good = long <= len(time) / 100 and very == 0
print("SMOOTH OK" if good else "SMOOTH FAILED: the picture stops now and then"); sys.exit(not good)
