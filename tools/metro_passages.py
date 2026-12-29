# The ways under the street as boxes, for tools/metro-ways.zsh on the empty map: floors, walls, slopes and shops as tools/citygen/src/under.rs lays them, with a street round every way up.
#   python3 tools/metro_passages.py <metro.json> <file> [stations ...]     each line: x y z, turn and slope in degrees, length width height (metres of the city's map)
import json, math, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); load = lambda n: json.load(open(f"{root}/art/spans/{n}"))
shapes = {s["name"]: s for s in load("Underpass.json")}; metro = json.load(open(sys.argv[1])); wanted = sys.argv[3:]; out = []
WALL = 2.5
def box(at, turn, pitch, size): out.append([*at, turn, pitch, *size])
def upright(a, b, thick, low, high):
    """A wall from a to b, its thickness to the right."""
    l = math.dist(a, b); dx, dy = (b[1] - a[1]) / l * thick / 2, -(b[0] - a[0]) / l * thick / 2
    box([(a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, (low + high) / 2], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 0, [l, thick, high - low])
def inside(p, ring): 
    odd = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: odd = not odd
    return odd
for net in load("UnderpassPlaces.json"):
    if net["kind"] != "station" or wanted and net["name"] not in wanted: continue
    o = [(net["lon"] - 49.8425) * 84931.25, (net["lat"] - 40.37) * 111041.76]
    # Its zero: from a gate of the metro's list, which stands in its door to the hall.
    doors = [(o[0] + p[1], o[1] + p[2], p[3]) for p in net["pieces"] if p[0].endswith("DoorToHall")]
    base = next(g["at"][2] - d[2] for g in metro["gates"] for d in doors if math.dist(g["at"][:2], d[:2]) < .5)
    for name, x, y, z, turn, long, wide in net["pieces"]:
        s = shapes[name]; t = math.radians(turn); at = [o[0] + x, o[1] + y]; z += base
        lies = lambda p: [at[0] + math.cos(t) * p[0] * long - math.sin(t) * p[1] * wide, at[1] + math.sin(t) * p[0] * long + math.cos(t) * p[1] * wide]
        for h in s["hit"]: m, q = h["middle"], h["size"]; box([*lies(m), z + m[2]], turn, 0, [q[0] * long, q[1] * wide, q[2]])
        a, b = s["size"]["x"], s["size"]["y"]
        # Bends and crossings bring no floor: here a plate over the whole piece.
        if any(k in name for k in ("Turn", "Arm", "Side")): box([*lies([sum(a) / 2, sum(b) / 2]), z - .15], turn, 0, [(a[1] - a[0]) * long, (b[1] - b[0]) * wide, .3])
        if "Turn90" in name:
            for p, q in (([a[0], b[0] / 2], [0, b[0]]), ([0, b[0]], [a[1], b[0] / 2])): upright(lies(p), lies(q), .3, z, z + WALL)
        if "FlightIn" in name:
            for p, q in (([a[0], b[0]], [a[1], b[0]]), ([a[1], b[1]], [a[0], b[1]])): upright(lies(p), lies(q), .3, z + min(s["size"]["z"][0], 0), z + WALL)
        for r in s["ramps"]:
            p, q = r["from"], r["to"]; run, rise = (q[0] - p[0]) * long, q[2] - p[2]; pitch = math.atan2(rise, run); mid = lies([(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]); down = .15
            box([mid[0] + math.cos(t) * math.sin(pitch) * down, mid[1] + math.sin(t) * math.sin(pitch) * down, z + (p[2] + q[2]) / 2 - math.cos(pitch) * down], turn, math.degrees(pitch), [math.hypot(run, rise) + .2, r["width"] * wide, .3])
    holes = [[[o[0] + p[0], o[1] + p[1]] for p in m["hole"]] for m in net["mouths"]]
    for m in net["mouths"]:
        c = [round(o[0] + m["at"][0]), round(o[1] + m["at"][1])]
        for i in range(-12, 13):
            for j in range(-12, 13):
                p = [c[0] + i, c[1] + j]
                if not any(inside(p, h) for h in holes): box([*p, base + m["z"] - .1], 0, 0, [1, 1, .2])
with open(sys.argv[2], "w") as f:
    for b in out: print(*[round(v, 3) for v in b], file=f)
print(f"{len(out)} boxes")
