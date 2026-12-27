"""Is State Flag Square good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <FlagPole.glb> hit=<FlagPoleHit.glb> [list=30]"""
import sys, os, json, struct
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
ALL = ('Wall', 'Pave', 'Marble', 'Paint', 'Steel', 'Gold', 'Glass')          # the flag is a sheet without thickness: no closed body
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot of the walls': (-9.6, -8.4), 'ledge, 2 to 3 m': (2., 3.), 'deck, 11 to 12 m': (11., 12.), 'marble foot, 14 to 15 m': (14., 15.2), 'pole, 60 to 100 m': (60., 100.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# From the map, the photographs and the maker of the pole, not from shape.py: README.md, "How the sizes were found"
X, Y = -3.8, 22.; TIP, MAST, FOOT_D, TOP_D = 212.5, 195.074, 5.70, 2.06; HOIST, FLY = 40., 80.; DECK, LEDGE, LOW = 11.3, 2.6, -1.8
OUTLINE = [(44.1, -110.4), (62.5, -106.5), (142.6, 9.3), (132.2, 38.6), (-27., 154.6), (-59.1, 157.), (-143.2, 47.4), (-130.7, 9.), (140.9, -70.8), (133.3, -84.4)]          # corners of the hill in OpenStreetMap


def square(say, P, F, M, names, N):
    faces = lambda *k: np.isin(M, [i for i, n in enumerate(names) if n in k]); of = lambda *k: P[np.unique(F[faces(*k)])]
    say(abs(P[:, 2].max() - TIP) < .6, f'tip at {P[:, 2].max():.2f} m, {TIP} from the maker and the photographs (within 0.6)'); w = of('Paint'); q = np.hypot(w[:, 0] - X, w[:, 1] - Y); foot = w[(q > 2.7) & (q < 2.9)][:, 2]; base = P[:, 2].max() - MAST
    for h, d in ((0., FOOT_D), (191., TOP_D)): b = w[(np.abs(w[:, 2] - base - h) < 1.) & (q < 3.3 if h < 1 else q < 1.2)]; r = np.hypot(b[:, 0] - X, b[:, 1] - Y); t = 2*np.median(r[r > d*.4]) if len(r) else 0; say(abs(t - d) < .25, f'pole {t:.2f} m thick at {h:.0f} m, the maker says {d}')
    f = F[faces('Flag')]; c = P[f]; a = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1).sum()/2; say(abs(a/(HOIST*FLY) - 1) < .005, f'flag {a:,.0f} m2, one flat sheet of {HOIST*FLY:,.0f}')
    g = P[np.unique(f)]; r = np.hypot(g[:, 0] - X, g[:, 1] - Y); e = g[r < r.min() + .25]; h = np.ptp(e[:, 2]); say(abs(h - HOIST) < 1., f'flag {h:.1f} m high at the pole, {HOIST} known (within 1)'); say(r.min() > 1.3 and g[:, 2].min() > 110, f'flag clear of the pole by {r.min() - 1.03:.2f} m, lowest point {g[:, 2].min():.0f} m')
    p, z = P[F[faces('Pave')]], N[faces('Pave')][:, 2]; up = p[z > .99]; area = np.linalg.norm(np.cross(up[:, 1] - up[:, 0], up[:, 2] - up[:, 0]), axis=1)/2; h = up[:, :, 2].mean(1)
    for name, v, least in (('deck', DECK, 20000), ('ledge', LEDGE, 20000), ('low blocks', LOW, 300)): m = np.abs(h - v) < .4; say(m.any() and area[m].sum() > least, f'{name}: {area[m].sum():,.0f} m2 within 40 cm of {v} m')
    s = of('Wall', 'Pave'); s = s[(s[:, 2] > -10) & (s[:, 2] < 3.5)]; d = max(np.hypot(s[:, 0] - x, s[:, 1] - y).min() for x, y in OUTLINE); say(d < 3.6, f'hill within {d:.1f} m of the corners in the map (at most 3.6)')
    say(faces('Gold').sum() > 5000 and faces('Light').sum() > 300, 'gold reliefs and lamps, each a material of its own'); say(P[:, 2].min() <= -12.4, f'foot at {P[:, 2].min():.2f} m, at least 3 m below the street at -9.5')


def flag_alone(path):
    """The game moves the flag, so it has to be a mesh and a node of its own, seen from both sides, with its place on the cloth as second place."""
    with open(path, 'rb') as f: f.read(12); n = struct.unpack('<II', f.read(8))[0]; d = json.loads(f.read(n))
    m = [i for i, x in enumerate(d['meshes']) if x['name'] == 'Flag']; ok = len(m) == 1 and any(x.get('mesh') == m[0] and x.get('name') == 'Flag' for x in d['nodes']); mats = {d['materials'][p['material']]['name'] for i in m for p in d['meshes'][i]['primitives']}; ok = ok and all('TEXCOORD_1' in p['attributes'] and d['materials'][p['material']].get('doubleSided') for i in m for p in d['meshes'][i]['primitives']); return ok and mats == {'Flag'} and not any(d['materials'][p['material']]['name'] == 'Flag' for i, x in enumerate(d['meshes']) if i not in m for p in x['primitives'])


if __name__ == '__main__':
    glb = [a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]
    def more(say, *a):
        square(say, *a); say(flag_alone(glb), 'the flag is a mesh and a node of its own, `Flag`, two-sided, with TEXCOORD_1'); q, t = check.tint(glb, 'Paint'); t = np.median(t[(np.hypot(q[:, 0] - X, q[:, 1] - Y) < 3.2) & (q[:, 2] > 30) & (q[:, 2] < 100)]); say(t > .64, f'pole {t:.2f} bright below the fins (at least 0.64): it is white')
    street = [(e[0], e[1], -7.8) for e in ring(178, 0., 26, x=0, y=20)] + [(e[0], e[1], -7.8) for e in ring(240, 0., 12, .2, x=0, y=20)]; deck = ring(34, 13., 14, x=X, y=Y) + ring(29, 13., 10, .3, x=X, y=Y) + ring(60, 13., 8, .2, x=-15, y=28)
    ledge = [(130., 5., 4.3), (122., -18., 4.3), (60., -93., 4.3), (30., -99., 4.3), (-133., 45., 4.3), (-126., 70., 4.3), (90., 45., 4.3), (110., 40., 4.3)]; stairs = [(136., -82., -7.6), (128., -74., -4.2), (112., -61., -.8), (95., -46.5, 4.3), (-80., -71., -4.2), (-52., -36., 4.3), (60., 108., 1.8), (50., 95., 7.)]
    high = ring(200, 70., 10, x=0, y=20) + ring(120, 190., 8, .2, x=X, y=Y) + ring(14, 16.6, 8, .2, x=X, y=Y) + ring(8, 19.2, 8, .1, x=X, y=Y)
    check.main(LINES, HEIGHTS, street + deck + ledge + stairs + high, ((-140, -108, -9.), (140, 155, 60.)), solid=ALL, more=more, hull_slack=1.5)
