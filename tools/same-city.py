"""What a change of the generator did to the city: compares two folders made with `SUMS=1 OUT=<name> zsh -f tools/citygen/check.zsh`.
    python3 tools/same-city.py target/old target/new [metres]
Tiles, copies, ground heights, streets and lists of the old map; what lies within so many metres (1000) of a tile that only the new one has counts as the seam."""
import array, json, os, sys
old, new, far = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1000.0
A, B = (json.load(open(os.path.join(d, "city.json"))) for d in (old, new))
T, W, S = A["tile"], A["west"], A["south"]
assert (T, W, S) == (B["tile"], B["west"], B["south"]), "the corner of the map moved: no tile has its old number"
def sums(d): return {l.split()[0]: l.split()[1:] for l in open(os.path.join(d, "sums.txt"))}
a, b = sums(old), sums(new)
def place(n): return tuple(int(v) for v in n.split("_")[-2:])
def tiles(s): return {place(n) for n in s if n.startswith(("tile_", "skin_"))}
more = tiles(b) - tiles(a)
def off(x0, y0, x1, y1):
    """Metres from a box to the nearest new tile."""
    return min((max(W + c * T - x1, x0 - W - (c + 1) * T, 0) ** 2 + max(S + r * T - y1, y0 - S - (r + 1) * T, 0) ** 2 for c, r in more), default=9e9) ** .5
near = {t for t in tiles(a) if off(W + t[0] * T, S + t[1] * T, W + (t[0] + 1) * T, S + (t[1] + 1) * T) < far}
print(f"{len(tiles(a))} old tiles, {len(more)} new ones, {len(near)} old ones less than {far:.0f} m from a new one")
bad = 0
for kind in ("tile", "skin", "copies"):
    was = {n: v for n, v in a.items() if n.startswith(kind)}
    other = [n for n, v in was.items() if b.get(n) != v]
    away = sorted((n for n in other if place(n) not in near), key=place)
    bad += len(away)
    print(f"{kind}: {len(was) - len(other)} of {len(was)} the same to the last byte, {len(other) - len(away)} others at the seam, {len(away)} away from it {away[:12]}")
def ground(d):
    f = open(os.path.join(d, "ground.bin"), "rb").read(); v = array.array("f"); v.frombytes(f); return int(v[3]), v[4:]
(na, ga), (nb, gb) = ground(old), ground(new)
rows, worst, odd = len(ga) // na, (0, 0, 0), 0
for j in range(rows):
    x, y = ga[j * na:(j + 1) * na], gb[j * nb:j * nb + na]
    if x == y: continue
    for i, (p, q) in enumerate(zip(x, y)):
        if p != q:
            d = off(*(W + i * 5, S + j * 5) * 2); worst = max(worst, (d, W + i * 5, S + j * 5)); odd += 1
bad += worst[0] >= far
print(f"ground: {odd} of {len(ga)} heights changed, the furthest {worst[0]:.0f} m from a new tile at {worst[1]:.0f} {worst[2]:.0f}")
def spots(x):
    if isinstance(x, dict): x = x.get("line") or x["at"]
    return x if isinstance(x[0], list) else [x]
for k in ("streets", "landmarks", "barriers", "props", "traffic_lights", "crossings", "first_drive", "north_drive"):
    def mine(city): return sorted(json.dumps({**x, "file": 0} if isinstance(x, dict) else x) for x in city[k] if all(off(p[0], p[1], p[0], p[1]) >= far for p in spots(x)))
    x, y = mine(A), mine(B); bad += x != y
    print(f"{k}: {len(x)} away from the seam, {'the same' if x == y else f'{len(set(x) ^ set(y))} DIFFERENT, like ' + str(list(set(x) ^ set(y))[:2])[:300]}; {len(A[k])} before, {len(B[k])} now")
def add(s, kinds, at): return sum(int(v[at]) for n, v in s.items() if n.startswith(kinds))
print(f"tiles: {add(a, ('tile_', 'skin_'), 1) / 1e9:.2f} GB and {add(a, ('tile_', 'skin_'), 2) / 1e6:.1f} million triangles before, {add(b, ('tile_', 'skin_'), 1) / 1e9:.2f} GB and {add(b, ('tile_', 'skin_'), 2) / 1e6:.1f} million now; copies {add(a, 'copies', 1)} before, {add(b, 'copies', 1)} now")
print("SAME CITY" if not bad else f"NOT THE SAME: {bad} things changed away from the seam"); sys.exit(bool(bad))
