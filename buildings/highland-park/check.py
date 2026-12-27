"""Is the viewing terrace good enough for the game? The checks are in kit/check.py, the numbers of this place here.
nice blender -b --factory-startup --python-exit-code 1 -P highland-park/check.py -- <HighlandPark.glb> hit=<HighlandParkHit.glb> [list=30] [measure=1] [spoil=gap|step]
spoil breaks the hull in memory first: gap takes a piece of railing away, step lifts one flight by 40 cm. Then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as H, terrace_lines as T
from check import ring
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OPT = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x)
ALL = ('Floor', 'Slate', 'Clad', 'Stone', 'Bronze', 'Glass', 'Steel', 'Paint')
HEIGHTS = {'all heights': (-1e9, 1e9), 'railings, .9 to 1.1 m': (.9, 1.1), 'first landing, -6 to -5.5 m': (-6., -5.5), 'second landing, -10.2 to -9.8 m': (-10.2, -9.8), 'beam of the cafe, 4.9 to 5.06 m': (4.9, 5.06), 'crowns of the lamps, 6.3 to 6.7 m': (6.3, 6.7)}
LINES = json.load(open(os.path.join(here, 'lines.json'))) if 'measure' not in OPT else {k: [0]*4 for k in HEIGHTS}
# corners of OpenStreetMap, metres east and north, not from shape.py: wall 626399388, ends of the steps 220886585, cafe 1082409253
WALL = [(-1005, -1479), (-1017, -1437), (-1022, -1419), (-1018, -1413), (-1025, -1409), (-1020, -1401), (-1023, -1392), (-1017, -1380), (-1027, -1373)]; HEAD, FOOT = (-1050, -1377), (-1077, -1275); HOUSE = [(-1065, -1448), (-1044, -1443), (-1032, -1488)]
PAVING, TREES = 'waves setts granite hexagon check brick slab tar'.split(), 'pine olive plane mulberry acacia cypress cone palm oleander bush tree'.split()


def inside(p, O): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0])*(p[1] - a[1])/(b[1] - a[1]) + a[0] for a, b in zip(O, O[1:] + O[:1])) % 2 == 1
def tree_of(P, F): return BVHTree.FromPolygons([tuple(q) for q in P.tolist()], F.tolist(), all_triangles=True)
def rail_line(): return [(a, b) for path in H.RAILS + H.ARMS for a, b in zip(path, path[1:])]


def place(say, P, F, M, names, N):
    top = P[(P[:, 2] > .9) & (P[:, 2] < 1.06)][:, :2]; near = lambda q, S: float(np.hypot(*(S - np.array(H.local(*q))).T).min())
    d = max(near(q, top) for q in WALL + HOUSE[:0]); say(d < .9, f'corners of the railing within {d:.2f} m of the wall in the map (at most 0.9)'); beam = P[(P[:, 2] > 4.8) & (P[:, 2] < 5.06)][:, :2]; d = max(near(q, beam) for q in HOUSE); say(d < .9, f'corners of the cafe within {d:.2f} m of the map (at most 0.9)')
    low = P[(P[:, 1] < -104) & (P[:, 2] > -19.6)]; q = H.local(*FOOT); d = np.hypot(low[:, 0].mean() - q[0], low[:, 1].mean() - q[1]); say(d < 3.5, f'foot of the big stairs {d:.2f} m from the end of the steps in the map (at most 3.5)')
    say(P[:, 2].min() <= -22.4 and P[:, 2].min() > -24, f'lowest wall {P[:, 2].min():.2f} m: 3 m under the foot of the stairs')
    # the hull: what one walks on is where the picture shows it, and the railings stop
    p, f, *_ = check.read(OPT['hit']); spoil = OPT.get('spoil')
    if spoil == 'step': q = (p[:, 1] > -12.1) & (p[:, 1] < -6.8) & (np.abs(p[:, 0]) < 4.01) & (p[:, 2] > -4.3); p[q, 2] += .4
    if spoil == 'gap': c = p[f].mean(1); f = f[~((np.abs(c[:, 0] + 16.6) < .8) & (c[:, 1] > 48) & (c[:, 1] < 66) & (np.ptp(p[f][:, :, 2], axis=1) < 3) & (c[:, 2] > -.7))]
    hit, seen = tree_of(p, f), tree_of(P, F); r = np.random.default_rng(4); bad, worst, n, shut = [], 0., 0, 0; zones = [(H.TERRACE, 0.), (T.PATH_W, H.LOW), (T.PATH_E, H.LOW)]; zones += [([(-3.9, b[2]), (3.9, b[2]), (3.9, b[1]), (-3.9, b[1])], b[3]) for b in H.BIG]
    for O, z in zones:
        xs, ys = [q[0] for q in O], [q[1] for q in O]
        for _ in range(260):
            q = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
            if not inside(q, O): continue
            a, b = (t.ray_cast(Vector((*q, z + 1.6)), Vector((0, 0, -1)))[0] for t in (hit, seen)); n += 1
            if a is None or b is None: bad.append((*q, z)); continue
            if b.z > z + .3: continue                               # a bench, a railing, a bin
            d = a.z - b.z
            if a.z > z + .3: shut += 1; continue                    # the block of a wall or a lamp is a little wider than what one sees
            worst = max(worst, abs(d)); bad += [] if -.03 < d < .19 else [(*q, z)]
    say(not bad, f'hull: the floor lies where one sees it, {n} looks, at most {worst*100:.0f} cm off (steps are ramps, 15 cm)', check.places(np.array(bad).reshape(-1, 3), 8) if bad else []); say(shut < .03*n, f'hull: {shut} of these looks meet a wall where one sees floor (at most 3 in 100)')
    # over the steps of the big stairs from bottom to top, every 5 cm: no jump higher than a walker's step
    for x in (-3.6, 0., 3.6):
        z = [hit.ray_cast(Vector((x, y, h)), Vector((0, 0, -1)))[0] for y, h in [(y, max([b[3] for b in H.BIG if b[2] <= y <= b[1]] or [0.]) + 1.7) for y in np.arange(-107.9, 3., .05)]]; ok = all(q is not None for q in z); j = max(abs(b.z - a.z) for a, b in zip(z, z[1:])) if ok else 9.; say(ok and j < .2, f'hull: up the big stairs at x {x}, highest jump {j*100:.0f} cm (at most 20)')
    for s, arm in enumerate(H.ARMS):
        way = [(14., 6.6 if s == 0 else 21.4, 0.), (18.2, 6.6 if s == 0 else 21.4, H.MID), (19.7, 7. if s == 0 else 21., H.MID), (19.7, 12.8 if s == 0 else 15.2, H.LOW), (24., 14., H.LOW)]; q = np.concatenate([np.linspace(a, b, 120) for a, b in zip(way, way[1:])]); z = [hit.ray_cast(Vector((*a[:2], a[2] + 1.5)), Vector((0, 0, -1)))[0] for a in q]; ok = all(a is not None for a in z); j = max(abs(b.z - a.z) for a, b in zip(z, z[1:])) if ok else 9.; say(ok and j < .2, f'hull: down the curved stairs {s + 1}, highest jump {j*100:.0f} cm (at most 20)')
    through, n = [], 0
    for a, b in rail_line():
        a, b = np.array(a), np.array(b); d = (b - a)[:2]; L = np.hypot(*d); m = np.array([d[1], -d[0]])/L
        for t in np.arange(.1, L, .25):
            q = a + (b - a)*t/L
            for h in (.35, .9): n += 1; o = Vector((*(q[:2] - m*1.0), q[2] + h)); g = hit.ray_cast(o, Vector((*m, 0)), 1.3)[0]; through += [] if g is not None else [tuple(q)]
    say(not through, f'hull: a walker is stopped at the railings, {len(through)} of {n} looks go through', check.places(np.array(through).reshape(-1, 3), 8) if through else [])
    # ground.json, places.json
    g = json.load(open(os.path.join(here, 'ground.json'))); ok = all(a['kind'] in ('plaza', 'lawn', 'asphalt') and (a['kind'] != 'plaza' or a['paving'] in PAVING) for a in g['areas']) and all(t['kind'] in TREES for t in g['trees']); say(ok, f"ground.json: {len(g['areas'])} areas, {len(g['trees'])} plants, only words the map knows")
    xy = lambda la, lo: H.local((lo - 49.8425)*84931.25, (la - 40.37)*111041.76); on = [t for t in g['trees'] if 'up' not in t and any(inside(xy(t['lat'], t['lon']), O) for O in (H.TERRACE, T.CAFE, T.PATH_E, T.PATH_W, [(-4.5, -108), (4.5, -108), (4.5, 0), (-4.5, 0)]))]; say(not on, f'{len(on)} plants stand on pavings or stairs'); q = json.load(open(os.path.join(here, 'places.json')))[0]; e = xy(q['lat'], q['lon']); say(np.hypot(*e) < .02 and abs((180 - q['looks'] - q['turn']) % 360) < .01, 'places.json: spot and turn agree')


EYES = ring(150, 45, 10, y=5.) + ring(75, 14, 8, .2, y=30.) + [(0, 45, 1.7), (-5, 80, 1.7), (3, 100, 1.7), (-10, 12, 1.7), (8, 14, 1.7), (-20, 25, 1.7), (0, -24, -4.6), (10, -24, -4.6), (-10, -24, -4.6), (0, -46, -8.8), (0, -70, -11.), (0, -107, -17.8), (25, 10, -2.4), (25, 22, -2.4), (-15, -4, -2.4), (-30, -40, 0), (35, -30, 1.), (12.9, 90, 2.1)]
check.main(LINES, HEIGHTS, EYES, ((-31, -108, -19), (37, 118, 8)), solid=ALL, more=None if 'measure' in OPT else place, hull_slack=.35)
