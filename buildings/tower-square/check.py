"""Is a house of the square good enough for the game? The checks are in ../kit/check.py, the numbers of each house in sizes.json (measured once with `measure`, so a later change that moves a wall is seen).
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Name.glb> hit=<NameHit.glb>          measure: writes the outer lines of this file into sizes.json"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import check
a = sys.argv[sys.argv.index('--') + 1:]; glb = [x for x in a if x.endswith('.glb') and '=' not in x][0]; name = os.path.splitext(os.path.basename(glb))[0]; table = os.path.join(here, 'sizes.json'); S = json.load(open(table)) if os.path.exists(table) else {}
P, *_ = check.read(glb); lo, hi = P.min(0), P.max(0); HEIGHTS = {'all heights': (-1e9, 1e9), 'upper half': (float((lo[2] + hi[2])/2) if name not in S else S[name]['half'], 1e9)}
if 'measure' in a:
    f = {}
    for k, (z0, z1) in HEIGHTS.items(): q = P[(P[:, 2] > z0) & (P[:, 2] < z1)]; f[k] = [round(float(v), 3) for v in (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max())]
    S[name] = dict(half=round(HEIGHTS['upper half'][0], 2), lines=f); HEIGHTS['upper half'] = (S[name]['half'], 1e9); json.dump(S, open(table, 'w'), indent=1); print('measured', name)
    sys.argv = [x for x in sys.argv if x != 'measure']
c = (lo + hi)/2; r = float(np.hypot(*(hi - lo)[:2])/2); ground = S.get(name, {}).get('ground', 1.0)
sys.path.insert(1, os.path.join(os.path.dirname(here), 'old-city')); import land; O = [x for x in json.load(open(os.path.join(os.path.dirname(here), 'old-city', 'place.json')))['models'] if x['name'] == name][0]; OX, OY = land.world(O['lat'], O['lon'])
eye = lambda x, y, up: (x, y, float(land.height(x + OX, y + OY)) - O['z'] + up)          # so high over the street of the game
EYES = [eye(c[0] + (r + d)*np.cos(t), c[1] + (r + d)*np.sin(t), z) for d, z, n in ((5., 1.7, 14), (14., 1.7, 9), (22., 26., 8)) for t in np.arange(n)*2*np.pi/n + d*.1]
def land_round():
    """The ground of the game round the house, so that nobody looks at it from below."""
    ox, oy = OX, OY
    n = 44; X, Y = np.meshgrid(np.linspace(lo[0] - 45, hi[0] + 45, n), np.linspace(lo[1] - 45, hi[1] + 45, n)); Z = np.array([float(land.height(x + ox, y + oy)) for x, y in zip(X.ravel(), Y.ravel())]) - O['z']; i = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel()
    return np.stack([X.ravel(), Y.ravel(), Z], 1), np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)])
if __name__ == '__main__': check.main(S.get(name, {}).get('lines', {k: (0, 0, 0, 0) for k in HEIGHTS}), HEIGHTS, EYES, ((lo[0], lo[1], max(lo[2], 1.)), (hi[0], hi[1], hi[2])), solid=('HeroStone', 'HeroRough', 'HeroPave', 'HeroCarved'), hull_slack={'TowerGarden': 10.}.get(name, 1.2), ground=land_round())
