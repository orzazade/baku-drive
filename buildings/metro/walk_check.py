"""Can a person walk from every door at the street to every place where people wait? Only `hit` and `ramps` of pieces.json count here: what one bumps into and stands on, not what one sees.
Alone (needs numpy, no Blender): python3 metro/walk_check.py [folder ...]     check.py runs it for every station as well."""
import collections, glob, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G, BODY, UP, DOWN, TALL = .1, .20, .36, .55, 1.75          # grid; half width of a person (the gates of Sahil leave 48 cm); highest step up and down; height


class Ground:
    """For every point of the grid the floors at it and the boxes a body there would touch."""
    def __init__(s, st, T):
        s.floor, s.wall = collections.defaultdict(list), collections.defaultdict(list)
        for e in st['pieces']:
            t = T[e['name']]; a = math.radians(e.get('turn', 0)); s.at = (e['x'], e['y'], e['z'], math.cos(a), math.sin(a), e['name'])
            for h in t['hit']:
                lo, hi = [np.array(h['middle']) + k*np.array(h['size'])/2 for k in (-1, 1)]
                if not ('urnstile' in e['name'] or e['name'].startswith('SahilGate')) or min(h['size'][:2]) > .15: s.box(lo, hi)          # the arms of a turnstile give way
            for h in t.get('ramps', []): s.ramp(np.array(h['from'], float), np.array(h['to'], float), h['width'])

    def points(s, x0, x1, y0, y1):
        """Points of the grid within a rectangle of the piece: their numbers, and x, y in the piece."""
        X, Y, _, c, q, _ = s.at; C = [(X + c*x - q*y, Y + q*x + c*y) for x in (x0, x1) for y in (y0, y1)]; N = [np.arange(math.ceil(min(p[i] for p in C)/G - 1e-6), math.floor(max(p[i] for p in C)/G + 1e-6) + 1) for i in (0, 1)]
        i, j = np.meshgrid(*N, indexing='ij'); u, v = i*G - X, j*G - Y; x, y = c*u + q*v, c*v - q*u; on = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1); return list(zip(i[on].tolist(), j[on].tolist())), x[on], y[on]

    def box(s, lo, hi):
        z = s.at[2]; b = BODY - 1e-6
        for k in s.points(lo[0] - b, hi[0] + b, lo[1] - b, hi[1] + b)[0]: s.wall[k].append((z + lo[2], z + hi[2], s.at[5]))
        for k in s.points(lo[0] - .011, hi[0] + .011, lo[1] - .011, hi[1] + .011)[0]: s.floor[k].append(z + hi[2])

    def ramp(s, a, b, w):
        u = (b - a)[:2]; L = float(np.hypot(*u)); u = u/L; v = np.array([-u[1], u[0]]); C = np.array([a[:2] + u*x + v*y for x in (-.02, L + .02) for y in (-w/2, w/2)]); K, x, y = s.points(C[:, 0].min(), C[:, 0].max(), C[:, 1].min(), C[:, 1].max()); f, g = (x - a[0])*u[0] + (y - a[1])*u[1], (x - a[0])*v[0] + (y - a[1])*v[1]
        for k, t, d in zip(K, f, g):
            if -.02 <= t <= L + .02 and abs(d) <= w/2: s.floor[k].append(s.at[2] + a[2] + (b[2] - a[2])*min(max(t/L, 0), 1))

    def step(s, k, z):
        """Height one stands at after a step to k from height z, or None and what is in the way."""
        top = max((t for t in s.floor.get(k, ()) if t <= z + UP), default=None)
        if top is None or top < z - DOWN: return None, 'no floor'
        return next(((None, n) for a, b, n in s.wall.get(k, ()) if a < top + TALL and b > top + UP), (top, None))

    def walk(s, x, y, z):
        """All one can reach from here: {point: heights}, and what stops at the very start."""
        k = (round(x/G), round(y/G)); t, why = s.step(k, z + .1); seen = collections.defaultdict(set); todo = collections.deque()
        if t is not None: todo.append((k, t)); seen[k].add(round(t, 1))
        while todo:
            (i, j), z = todo.popleft()
            for k in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                t, _ = s.step(k, z)
                if t is not None and round(t, 1) not in seen[k]: seen[k].add(round(t, 1)); todo.append((k, t))
        return seen, why


def blocked(st, T):
    """[(where, what is wrong)]: doors at the street from which one does not come to all places where people wait."""
    g = Ground(st, T); out = []; good = {}; W = [w['at'] for w in st['waiting']]
    for d in st['doors']:
        if not d['name'].startswith('street'): continue
        a = math.radians(d['turn']); x, y = d['x'] + .6*math.cos(a), d['y'] + .6*math.sin(a)          # one step behind the sill
        if any(abs(t - d['z']) < .06 for t in good.get((round(x/G), round(y/G)), ())): continue          # one comes here from a door that is good
        at, why = g.walk(x, y, d['z'])
        near = lambda w: any(abs(t - w[2]) < .4 for i in range(-4, 5) for j in range(-4, 5) for t in at.get((round(w[0]/G) + i, round(w[1]/G) + j), ())); n = sum(not near(w) for w in W)
        if not n: good = at
        if n: out.append(('walk', f"{d['name']}: " + (f'one stands in {why}' if why and why != 'no floor' else 'no floor behind it' if why else f'{n} of {len(W)} places to wait are out of reach')))
    return out


if __name__ == '__main__':
    shared = json.load(open(os.path.join(HERE, 'pieces.json'))); bad = 0
    for h in [os.path.abspath(a) for a in sys.argv[1:]] or sorted(os.path.dirname(p) for p in glob.glob(os.path.join(HERE, '..', 'metro*', 'station.json'))):
        st = json.load(open(os.path.join(h, 'station.json'))); T = {t['name']: t for t in shared + json.load(open(os.path.join(h, 'pieces.json')))}; L = blocked(st, T); bad += len(L); print(os.path.basename(h), *(['good'] if not L else [f'WRONG {b}' for _, b in L]), sep='  ', flush=True)
    sys.exit(bad > 0)
