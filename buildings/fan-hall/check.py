"""Is FanHall.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/FanHall.glb [hit=<dir>/FanHallHit.glb] [measure=1] [own=1] [spoil=west|east|blades|arc|bars|roof|door|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import WEST, EAST, SILL, TOP
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'wall': (4., 15.), 'roof edge': (17.2, 17.6)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(50, 1.6, 24) + check.ring(60, 40., 12, .2) + [(-30., y, 1.6) for y in (-12., -4., 6.)] + [(22., y, 1.6) for y in (-8., 4., 16.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    metal, g = at('HeroMetal'), at('Glass'); near = lambda p, q, d=.6: (np.abs((x - p[0])*(q[1] - p[1]) - (y - p[1])*(q[0] - p[0]))/np.hypot(q[0] - p[0], q[1] - p[1]) < d) & ((x - p[0])*(q[0] - p[0]) + (y - p[1])*(q[1] - p[1]) > 0) & ((x - q[0])*(q[0] - p[0]) + (y - q[1])*(q[1] - p[1]) < 0); face = lambda p, q: (n0*(q[1] - p[1]) - n1*(q[0] - p[0]))/np.hypot(q[0] - p[0], q[1] - p[1]) > .95
    G = [(WEST[i], WEST[i + 1]) for i in (0, 2, 4)] + [(EAST[i], EAST[i + 1]) for i in (0, 2, 4)]; B = [(WEST[i], WEST[i + 1]) for i in (1, 3, 5)] + [(EAST[i], EAST[i + 1]) for i in (1, 3, 5)]
    if bad == 'west': keep &= ~(g & near(*G[1]))
    if bad == 'east': keep &= ~(g & near(*G[4]))
    if bad == 'blades': keep &= ~(metal & near(*B[0], .1) & face(*B[0]))
    if bad == 'arc': keep &= ~(metal & (np.hypot(x + 9.4, y - 11.) < 3.))
    if bad == 'bars': keep &= ~(metal & (z > SILL + .5) & (z < TOP - 3.) & (np.ptp(t[..., 2], axis=1) < .13))
    if bad == 'roof': keep &= ~at('HeroRoof')
    if bad == 'door': keep &= ~(g & (y < -4.) & (x > 8.) & (z < 3.))
    a = [float(size[keep & g & near(*k) & face(*k)].sum()) for k in G]; say(min(a[:3]) > 45. and min(a[3:]) > 22., 'glass strips in the steps: ' + ', '.join(f'{v:.0f}' for v in a) + ' m2'); c1 = [float(size[keep & metal & near(*k, .1) & face(*k)].sum()) for k in B]; say(min(c1) > 60., f'six blind blade faces, at least {min(c1):.0f} m2'); o = [float(size[keep & metal & (np.hypot(x - p, y - q) < 3.) & (np.abs(n2) < .1)].sum()) for p, q in ((-15.9, 3.6), (-9.4, 11.), (-3.8, 14.9))]; say(min(o) > 60., f'the curved outer blade is closed, at least {min(o):.0f} m2 at three places')
    r = int((keep & metal & (z > SILL + .5) & (z < TOP - 3.) & (np.ptp(t[..., 2], axis=1) < .13)).sum()); say(r > 300, f'level bars on the glass ({r} triangles)'); f = float(size[keep & at('HeroRoof') & (n2 > .9)].sum()); say(f > 500., f'flat roof, {f:.0f} m2'); d = float(size[keep & g & (y < -4.) & (x > 8.) & (z < 3.) & (n1 < -.8)].sum()); say(d > 5., f'glass door in the south step, {d:.1f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-18.7, -15.1, .1), (14.2, 17.7, 18.4)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
