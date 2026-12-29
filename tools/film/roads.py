"""Lines to drive along, from the streets of the city: walk(at, toward, metres, side) starts on the street nearest to `at`, goes `toward` that way and keeps going straight on where streets meet."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CITY = json.load(open(ROOT + '/target/city/city.json'))
STREETS = [s for s in CITY['streets'] if s['kind'] not in ('footway', 'steps', 'path', 'cycleway', 'pedestrian') and len(s['line']) > 1]
CELL = 60
POINTS = {}
for i, s in enumerate(STREETS):
    for k, p in enumerate(s['line']): POINTS.setdefault((int(p[0] // CELL), int(p[1] // CELL)), []).append((i, k))

def unit(a, b):
    d = math.dist(a[:2], b[:2]) or 1e-9
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)

def kept(find):
    """A way through 23,000 streets takes a second to find, a film has forty: each is looked for once, until the map is another one."""
    import atexit, functools, pickle
    at = ROOT + '/target/film/ways-%s.pickle' % find.__name__; of = os.path.getmtime(ROOT + '/target/city/city.json'), os.path.getmtime(__file__)
    try:
        with open(at, 'rb') as f: was, ways = pickle.load(f)
    except (OSError, EOFError, ValueError): was, ways = None, {}
    if was != of: ways = {}
    new = []
    def save():
        if new:
            os.makedirs(os.path.dirname(at), exist_ok=True)
            with open(at + '.new', 'wb') as f: pickle.dump((of, ways), f)
            os.replace(at + '.new', at)
    atexit.register(save)
    @functools.wraps(find)
    def looks(*a, **k):
        if k.get('say'): return find(*a, **k)
        key = repr((a, sorted(k.items())))
        if key not in ways: ways[key] = find(*a, **k); new.append(key)
        return [list(p) if isinstance(p, list) else p for p in ways[key]]
    return looks

@kept
def walk(at, toward, metres, side=0.0, names=None, step=6.0, say=False):
    best = min(((math.dist(p[:2], at), i, k) for i, s in enumerate(STREETS) if not names or s.get('name') in names for k, p in enumerate(s['line'])), key=lambda x: x[0])
    _, i, k = best
    line = STREETS[i]['line']; want = unit(at, toward)
    def way(k, sign): return unit(line[k], line[max(0, min(len(line) - 1, k + sign))])
    go = max((1, -1), key=lambda g: sum(a * b for a, b in zip(way(k, g), want)) if 0 <= k + g < len(line) else -2)
    out = [line[k]]; done = 0.0; used = {i}
    if say: print('on', STREETS[i].get('name'), STREETS[i]['kind'], 'one way' if STREETS[i].get('one_way') else '', 'half %.1f' % STREETS[i]['half'][0], 'off %.0f m' % best[0])
    while done < metres:
        if 0 <= k + go < len(line):
            k += go; done += math.dist(out[-1][:2], line[k][:2]); out.append(line[k]); continue
        here, heads = out[-1], unit(out[-2], out[-1]) if len(out) > 1 else want
        near = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j, n in POINTS.get((int(here[0] // CELL) + dx, int(here[1] // CELL) + dy), []):
                    l = STREETS[j]['line']; off = math.dist(l[n][:2], here[:2])
                    if j == i or off > 6 or abs(l[n][2] - here[2]) > 2: continue
                    for g in (1,) if STREETS[j].get('one_way') else (1, -1):
                        if not 0 <= n + g < len(l) or j in used: continue
                        far = l[max(0, min(len(l) - 1, n + 3 * g))]
                        # Of two ways straight on the longer one: the other may be a stub.
                        near.append((sum(a * b for a, b in zip(unit(l[n], far), heads)) - off * 0.03 + min(math.dist(l[n][:2], l[-1 if g > 0 else 0][:2]), 60) * 0.001, j, n, g))
        if not near or max(near)[0] < 0.5: break
        _, j, k, go = max(near); used.add(j)
        if say and STREETS[j].get('name') != STREETS[i].get('name'): print('  at %.0f m on %s' % (done, STREETS[j].get('name')))
        i = j; line = STREETS[j]['line']
    # Even steps, moved to the side (metres to the right), and rounded off a little.
    even = [out[0]]
    for a, b in zip(out, out[1:]):
        n = max(1, round(math.dist(a[:2], b[:2]) / step))
        even += [[a[d] + (b[d] - a[d]) * m / n for d in range(3)] for m in range(1, n + 1)]
    for _ in range(3): even = [even[0]] + [[(a[d] + 2 * b[d] + c[d]) / 4 for d in range(3)] for a, b, c in zip(even, even[1:], even[2:])] + [even[-1]]
    res = []
    for n, p in enumerate(even):
        u = unit(even[max(0, n - 1)], even[min(len(even) - 1, n + 1)]); res.append([round(p[0] + u[1] * side, 2), round(p[1] - u[0] * side, 2), round(p[2], 2)])
    return res

if __name__ == '__main__':
    import sys
    a = [float(v) for v in sys.argv[1:6]]; w = walk(a[:2], a[2:4], a[4], float(sys.argv[6]) if len(sys.argv) > 6 else 0.0, say=True)
    d = 0; last = -99
    for p, q in zip(w, w[1:]):
        if d - last >= float(sys.argv[7] if len(sys.argv) > 7 else 100): print('%.0f m: %.0f %.0f %.1f' % (d, *p), end=' | '); last = d
        d += math.dist(p[:2], q[:2])
    print()


@kept
def route(points, step=6.0):
    """The lanes from place to place, as the races are laid (tools/runs.py): one way streets are kept, corners are round. `walk` only follows a street."""
    import os, sys
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import runs
    return [[round(v, 2) for v in p] for p in runs.even(runs.along(runs.roads, points), step)]
