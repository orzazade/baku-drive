"""What the graphics chip spends a picture on, from the sheet Unreal writes with -csvGpuStats: speed-parts.py <sheet.csv> <views.txt>"""
import csv, sys
csv.field_size_limit(1 << 30)
sheet, views = sys.argv[1:3]
rows = list(csv.reader(open(sheet, errors="replace")))
at = max(i for i, r in enumerate(rows) if "FrameTime" in r) if any("FrameTime" in r for r in rows) else 0
names = rows[at]; rows = [r for r in rows[1:] if len(r) >= len(names) - 1 and r is not names]
if "View/PosX" not in names: sys.exit("PARTS FAILED: the sheet has no places in it: " + ", ".join(names)[:300])
col = {n: i for i, n in enumerate(names)}
def num(r, n):
    try: return float(r[col[n]])
    except (ValueError, IndexError): return 0.0
spots = [(l.split()[0], *map(float, l.split()[1:3])) for l in open(views) if l.strip()]
chip = [n for n in names if n.startswith("GPU/")]
held, last, calm = {}, None, 0.0
for r in rows:
    x, y, ms = num(r, "View/PosX") / 100, num(r, "View/PosY") / 100, num(r, "FrameTime")
    far, name = min((min(abs(x - a) + abs(y - s * b) for s in (1, -1)), n) for n, a, b in spots)
    # The first moments after a jump, and pictures that took very long, say nothing.
    calm = 0.0 if name != last else calm + ms / 1000; last = name
    if far < 5 and calm > 1.2 and ms < 100: held.setdefault(name, []).append(r)
if not held: sys.exit("PARTS FAILED: no picture of the sheet was taken at a spot")
mean = {n: {c: sum(num(r, c) for r in rs) / len(rs) for c in chip} for n, rs in held.items()}
order = sorted(chip, key=lambda c: -sum(m[c] for m in mean.values()))
print("milliseconds".ljust(34) + "".join(n[:9].rjust(10) for n in mean))
for c in order[:16]: print(c[4:36].ljust(34) + "".join(f"{m[c]:10.1f}" for m in mean.values()))
