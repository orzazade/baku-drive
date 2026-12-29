"""Does a flight go through a house? clear.path(keys) gives the places where the eye comes too near to a wall, a roof, a famous building or the ground.
   The houses are those of the last map (target/city/houses.json), the famous ones their boxes (the outer size of the .glb)."""
import json, math, os, struct
import roads
ROOT = os.environ.get('CITY_ROOT', roads.ROOT); CELL = 60.0
def _load():
    houses, high = {}, {}
    for h in json.load(open(ROOT + '/target/city/houses.json')):
        if not h['rings']: continue
        r = h['rings'][0]; k = (int((sum(p[0] for p in r) / len(r) + 6000) // 500), int((sum(p[1] for p in r) / len(r) + 4250) // 500))      # how high the houses of a tile are
        high[k] = max(high.get(k, 22), max(h['top'], h['base'] + (h.get('guess') or 0)) - min(h.get('low', h['base']), h['base']) + 8)
        ring = h['rings'][0]; top = max(h['top'], h['base'] + (h.get('guess') or 0)) + 1.5
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        for i in range(int(min(xs) // CELL), int(max(xs) // CELL) + 1):
            for j in range(int(min(ys) // CELL), int(max(ys) // CELL) + 1): houses.setdefault((i, j), []).append((ring, top, h['id']))
    marks = []
    for l in roads.CITY['landmarks']:
        with open(os.path.join(ROOT, l['file']), 'rb') as f:
            f.read(12); n, = struct.unpack('<I', f.read(4)); f.read(4); d = json.loads(f.read(n))
        lo, hi = [1e9] * 3, [-1e9] * 3
        for m in d['meshes']:
            for p in m['primitives']:
                a = d['accessors'][p['attributes']['POSITION']]
                for k in range(3): lo[k] = min(lo[k], a['min'][k]); hi[k] = max(hi[k], a['max'][k])
        # glTF: x right, y up, z towards us (the front). The turn is a compass bearing of the front, plus 180.
        marks.append((l['name'], l['at'], math.radians(l['turn']), (lo[0], hi[0]), (-hi[2], -lo[2]), hi[1]))
    return houses, marks, high
def _kept():
    """Reading the houses takes half a minute, so the answer is kept until the map is another one."""
    import pickle
    at = roads.ROOT + '/target/film/clear.pickle'; of = max(os.path.getmtime(ROOT + '/target/city/' + f) for f in ('houses.json', 'city.json'))
    if os.path.exists(at):
        with open(at, 'rb') as f: was, what = pickle.load(f)
        if was == of: return what
    what = _load(); os.makedirs(os.path.dirname(at), exist_ok=True)
    with open(at, 'wb') as f: pickle.dump((of, what), f)
    return what
HOUSES, MARKS, HIGH = _kept()
BOX = {m[0]: m for m in MARKS}
def ground(x, y):
    p = min((p for s in roads.STREETS for p in s['line'][::3]), key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2); return p[2] if math.dist(p[:2], (x, y)) < 250 else -29.0
def _edge(p, ring):
    inside, near = False, 1e9
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: inside = not inside
        d = (b[0] - a[0], b[1] - a[1]); L = d[0] ** 2 + d[1] ** 2; t = max(0, min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / L)) if L else 0
        near = min(near, math.dist(p, (a[0] + d[0] * t, a[1] + d[1] * t)))
    return 0.0 if inside else near
def at(p, room=4.0):
    out = []
    for ring, top, who in {id(h[0]): h for i in (-1, 0, 1) for j in (-1, 0, 1) for h in HOUSES.get((int(p[0] // CELL) + i, int(p[1] // CELL) + j), ())}.values():
        if p[2] < top + 1.0 and (d := _edge(p[:2], ring)) < room: out.append('house %s %.0f m, its top %.0f' % (who, d, top))
    for name, o, t, X, Y, high in MARKS:
        if p[2] > o[2] + high + 1 or math.dist(p[:2], o[:2]) > 400: continue
        dx, dy = p[0] - o[0], p[1] - o[1]
        u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
        u2, v2 = dx * math.cos(t) - dy * math.sin(t), dx * math.sin(t) + dy * math.cos(t)
        if X[0] - 2 < u2 < X[1] + 2 and Y[0] - 2 < v2 < Y[1] + 2: out.append('%s, its top %.0f' % (name, o[2] + high))
    return out
def spline(keys, t):
    k = max(i for i in range(len(keys)) if keys[i][0] <= t + 1e-9); k = min(k, len(keys) - 2)
    a, b = keys[k], keys[k + 1]; w = (t - a[0]) / (b[0] - a[0]); p, q = keys[max(k - 1, 0)], keys[min(k + 2, len(keys) - 1)]; T = b[0] - a[0]
    out = []
    for i in range(1, len(a)):
        ma = (b[i] - p[i]) / max(b[0] - p[0], 1e-6); mb = (q[i] - a[i]) / max(q[0] - a[0], 1e-6)
        out.append((2*w**3 - 3*w**2 + 1) * a[i] + (w**3 - 2*w**2 + w) * T * ma + (-2*w**3 + 3*w**2) * b[i] + (w**3 - w**2) * T * mb)
    return out
def path(keys, room=4.0, step=.05):
    bad, last, t = [], None, keys[0][0]
    while t <= keys[-1][0]:
        p = spline(keys, t)
        for what in at(p[:3], room)[:2]:
            if what != last: bad.append('%.2f s at %.0f %.0f %.0f: %s' % (t, *p[:3], what)); last = what
        t += step
    return bad
def sees(eye, to, but=()):
    """How much of the way to `to` is free: 1 when no house stands between (the last tenth does not count)."""
    n = max(2, int(math.dist(eye[:2], to[:2]) / 4))
    for i in range(1, int(n * .9)):
        w = i / n; p = [eye[k] + (to[k] - eye[k]) * w for k in range(3)]
        for ring, top, who in HOUSES.get((int(p[0] // CELL), int(p[1] // CELL)), ()):
            if p[2] < top - 1 and _edge(p[:2], ring) == 0: return w
    return 1.0
def front(name, want=30, near=None, ups=(3, 8, 16, 26)):
    """The best places to look at a famous building from: [(how good, bearing from it, metres, up)], best first. Its front looks to its turn plus 180."""
    _, o, t, X, Y, high = BOX[name]; wide = X[1] - X[0]; deep = Y[1] - Y[0]; face = (math.degrees(t) + 180) % 360; out = []
    points = [(u, h) for u in (-.45, -.2, 0, .2, .45) for h in (.25, .6, .95)]
    for off in range(-60, 61, 10):
        b = math.radians(face + off); need = max(wide * abs(math.cos(math.radians(off))) + deep * abs(math.sin(math.radians(off))), high * 1.6)
        for far in (.75, .95, 1.2, 1.5):
            d = need * far + deep / 2
            if near and d > near: continue
            for up in ups:
                eye = (o[0] + math.sin(b) * d, o[1] + math.cos(b) * d, o[2] + up)
                if at(eye, 3.0): continue
                f = math.radians(face); side = (math.cos(f), -math.sin(f)); fr = (math.sin(f) * deep / 2, math.cos(f) * deep / 2)
                good = sum(sees(eye, (o[0] + fr[0] + side[0] * u * wide, o[1] + fr[1] + side[1] * u * wide, o[2] + h * high)) >= 1 for u, h in points) / len(points)
                out.append((round(good - abs(abs(off) - want) / 200 - abs(far - .95) / 6 - up / 200, 3), round(math.degrees(b)) % 360, round(d), up))
    return sorted(out, reverse=True)
