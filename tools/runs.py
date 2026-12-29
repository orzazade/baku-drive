"""His father's ways (mapdata/runs/runs.json) laid on the streets of the city: runs.json for the game. tools/unreal-city.zsh runs it on each new map.
python3 tools/runs.py [<city.json>] [<where to>]"""
import array, collections, heapq, json, math, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); data = os.path.join(root, "unreal/Content/City/Data")
given = sys.argv if __name__ == "__main__" else ["", os.path.join(root, "target/city/city.json")]      # the film (tools/film/roads.py) only borrows `along` and `even`
city = given[1] if len(given) > 1 else os.path.join(data, "city.json"); out = given[2] if len(given) > 2 else os.path.join(data, "runs.json")
streets = json.load(open(city))["streets"]
ground = next((g for g in (os.path.join(os.path.dirname(city), "ground.bin"), os.path.join(root, "target/city/ground.bin")) if os.path.exists(g)), None) or sys.exit("RUNS FAILED: no ground.bin beside the city")
ground = array.array("f", open(ground, "rb").read())
FEET = {"footway", "steps", "path", "pedestrian", "cycleway"}
near = lambda p: (round(p[0], 1), round(p[1], 1))
roads, paths = collections.defaultdict(list), collections.defaultdict(list); heights = collections.defaultdict(list)
for s in streets:
    right = 0 if s["one_way"] else min(1.9, s["width"] / 4)   # as the traffic keeps
    for a, b in zip(s["line"], s["line"][1:]):
        for p in (a, b): heights[int(p[0] // 50), int(p[1] // 50)].append(p)
        d = math.dist(a[:2], b[:2]); A, B = near(a), near(b)
        paths[A].append((B, d, a, b, 0)); paths[B].append((A, d, b, a, 0))
        if s["kind"] in FEET: continue
        if s["one_way"] != -1: roads[A].append((B, d, a, b, right))
        if s["one_way"] != 1: roads[B].append((A, d, b, a, right))
def after(ways, starts, far):
    """All that can be reached from these places (each with what it cost so far) within `far` metres."""
    best = dict(starts); came = {}; queue = [(d, n) for n, d in starts.items()]; heapq.heapify(queue)
    while queue:
        d, n = heapq.heappop(queue)
        if d > best[n] or d > far: continue
        for m, long, u, v, right in ways[n]:
            if d + long < best.get(m, 1e18): best[m] = d + long; came[m] = (n, u, v, right); heapq.heappush(queue, (d + long, m))
    return best, came
def along(ways, points):
    """The streets through these places, a little to the right of their middle. A place may mean any street within 16 m: a big road has two sides, and only one of them goes that way."""
    may = lambda p: {n: 3 * math.dist(n, p) for n in ways if math.dist(n, p) < 16} or {min(ways, key=lambda n: math.dist(n, p)): 0}
    costs = may(points[0]); legs = []
    for p, q in zip(points, points[1:]):
        best, came = after(ways, costs, max(costs.values()) + 6 * math.dist(p, q) + 600)
        costs = {n: best[n] + extra for n, extra in may(q).items() if n in best}; legs.append(came)
        if not costs: raise SystemExit(f"RUNS FAILED: no street from {p} to {q}")
    n = min(costs, key=costs.get); line = []
    for came in reversed(legs):
        while n in came:
            n, u, v, right = came[n]; d = math.dist(u[:2], v[:2]) or 1; x, y = (v[1] - u[1]) / d * right, -(v[0] - u[0]) / d * right
            line = [[u[0] + x, u[1] + y, u[2]], [v[0] + x, v[1] + y, v[2]]] + line
    return line
def on_foot(p):
    """Not on a street: the height is that of a street within 12 m, else that of the ground. (By the sea no street is near, and those points hung 20 m in the air.)"""
    found = [q for x in (-1, 0, 1) for y in (-1, 0, 1) for q in heights[int(p[0] // 50) + x, int(p[1] // 50) + y] if math.dist(q[:2], p) < 12]
    if found: return [p[0], p[1], min(found, key=lambda q: math.dist(q[:2], p))[2]]
    u, v = (p[0] - ground[0]) / ground[2], (p[1] - ground[1]) / ground[2]; i, j, n = int(u), int(v), int(ground[3]); u -= i; v -= j; g = lambda a, b: ground[4 + b * n + a]
    if not (0 <= i < n - 1 and 0 <= j and 4 + (j + 1) * n + i + 1 < len(ground)): raise SystemExit(f"RUNS FAILED: no ground at {p}")
    return [p[0], p[1], (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v]
def even(line, step=6.0):
    """A point every few metres, and the corners between two streets rounded."""
    o = [line[0]]; left = step
    for a, b in zip(line, line[1:]):
        d = math.dist(a[:2], b[:2]); t = left
        while t <= d and d > 0: o.append([a[k] + (b[k] - a[k]) * t / d for k in range(3)]); t += step
        left = t - d
    if math.dist(o[-1][:2], line[-1][:2]) > 1: o.append(line[-1])
    for _ in range(2): o = o[:1] + [[(a[k] + 2 * b[k] + c[k]) / 4 for k in range(3)] for a, b, c in zip(o, o[1:], o[2:])] + o[-1:]
    return o
if __name__ == "__main__":
    made = []
    for r in json.load(open(os.path.join(root, "mapdata/runs/runs.json")))["runs"]:
        p = r["points"]
        # Close points on foot are the line itself: across a square, along a rail. Far ones are joined by the lanes.
        if r.get("free") or (r["by"] == "foot" and max(math.dist(a, b) for a, b in zip(p, p[1:])) < 80): line = [on_foot(q) for q in p]
        else: line = along(paths if r["by"] == "foot" else roads, p)
        line = even(line); long = sum(math.dist(a[:2], b[:2]) for a, b in zip(line, line[1:])); straight = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
        # A way much longer than its points: they lie on two streets that do not meet there.
        if long > straight * 1.35 + 20: raise SystemExit(f"RUNS FAILED: {r['id']} is {long:.0f} m on the streets and {straight:.0f} m from point to point")
        # The father is beaten at the second or third try, not at the first.
        made.append(dict(id=r["id"], name=r["name"], by=r["by"], free=r.get("free", False), time=r.get("time") or round(r.get("best", r.get("guess")) * 1.06, 1), line=[[round(c, 1) for c in q] for q in line]))
        print(f"{r['id']}: {long:.0f} m, {made[-1]['time']} s, by {r['by']}")
    json.dump(dict(runs=made), open(out, "w"), ensure_ascii=False)
    print(f"RUNS OK, {len(made)} ways")
