"""Is one of the old stone buildings good enough for the game? The checks are in ../kit/check.py; the outlines are in sizes.json (written once with `measure`, so a later change that moves a wall is seen).
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Name.glb> hit=<NameHit.glb>"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import check
if 'fine' in sys.argv: check.places = lambda P, n: [f'        {np.round(q, 2).tolist()}' for q in np.asarray(P)[:n]]; sys.argv.remove('fine')
a = sys.argv[sys.argv.index('--') + 1:]; glb = [x for x in a if x.endswith('.glb') and '=' not in x][0]; name = os.path.splitext(os.path.basename(glb))[0]; table = os.path.join(here, 'sizes.json'); S = json.load(open(table)) if os.path.exists(table) else {}
P, *_ = check.read(glb); lo, hi = P.min(0), P.max(0); HEIGHTS = {'all heights': (-1e9, 1e9), 'upper half': (float((lo[2] + hi[2])/2) if name not in S else S[name]['half'], 1e9)}
if 'measure' in a:
    f = {}
    for k, (z0, z1) in HEIGHTS.items(): q = P[(P[:, 2] > z0) & (P[:, 2] < z1)]; f[k] = [round(float(v), 3) for v in (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max())]
    import fcntl; new = dict(half=round(HEIGHTS['upper half'][0], 2), lines=f)
    with open(table, 'a+') as h: fcntl.flock(h, fcntl.LOCK_EX); h.seek(0); S = json.loads(h.read() or '{}'); S[name] = new; h.seek(0); h.truncate(); json.dump(dict(sorted(S.items())), h, indent=1)
    HEIGHTS['upper half'] = (S[name]['half'], 1e9)
    sys.argv = [x for x in sys.argv if x != 'measure']
c = (lo + hi)/2; r = float(np.hypot(*(hi - lo)[:2])/2); ground = S.get(name, {}).get('ground', 1.0)
sys.path.insert(1, os.path.join(os.path.dirname(here), 'old-city')); import land; O = [x for x in json.load(open(os.path.join(os.path.dirname(here), 'old-city', 'place.json')))['models'] if x['name'] == name][0]; OX, OY = land.world(O['lat'], O['lon']); Z0 = float(land.height(OX, OY)) + O['over_street']
eye = lambda x, y, up: (x, y, float(land.height(x + OX, y + OY)) - Z0 + up)          # so high over the street of the game
EYES = [eye(c[0] + (r + d)*np.cos(t), c[1] + (r + d)*np.sin(t), z) for d, z, n in ((5., 1.7, 14), (14., 1.7, 9), (22., 26., 8)) for t in np.arange(n)*2*np.pi/n + d*.1]
def land_round():
    """The ground of the game round the house, so that nobody looks at it from below."""
    ox, oy = OX, OY
    n = 44; X, Y = np.meshgrid(np.linspace(lo[0] - 45, hi[0] + 45, n), np.linspace(lo[1] - 45, hi[1] + 45, n)); Z = np.array([float(land.height(x + ox, y + oy)) for x, y in zip(X.ravel(), Y.ravel())]) - Z0; i = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel()
    for q in O.get('holes', ()):          # what is cut out of the ground of the game
        q = np.array([land.world(*v) for v in q]) - [OX, OY]; c = q.mean(0); q = c + (q - c)*1.25; s = [(b[0] - a[0])*(Y.ravel() - a[1]) - (b[1] - a[1])*(X.ravel() - a[0]) for a, b in zip(q, np.roll(q, -1, 0))]; Z = np.where(np.all(np.array(s) > 0, 0) | np.all(np.array(s) < 0, 0), Z - 3., Z)
    return np.stack([X.ravel(), Y.ravel(), Z], 1), np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)])
if __name__ == '__main__': check.main(S.get(name, {}).get('lines', {k: (0, 0, 0, 0) for k in HEIGHTS}), HEIGHTS, EYES, ((lo[0], lo[1], max(lo[2], 1.)), (hi[0], hi[1], hi[2])), solid=('HeroStone', 'HeroRough', 'HeroPave', 'HeroPlain'), hull_slack={'KhansPalace': 5.5, 'SmallInn': 6.0}.get(name, 1.6), ground=land_round())
