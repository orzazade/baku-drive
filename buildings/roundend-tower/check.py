"""Is RoundendTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RoundendTower.glb [hit=<dir>/RoundendTowerHit.glb] [measure=1] [own=1] [spoil=oval|pillars|shops|bays|windows|balcony|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, BASE, HIGH, N as FLOORS, P as LINE, OVAL
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'flats': (12., 40.), 'roof edge': (44.0, 44.5)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(56, 1.6, 24) + check.ring(95, 58., 12, .2) + [(x, -20., 1.6) for x in (-9., 0., 9.)] + [(23., -14., 1.6), (25., 0., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    a, b = np.array(LINE[2]), np.array(LINE[3]); m = (a + b)/2; d = (b - a)/np.linalg.norm(b - a); out = np.array([d[1], -d[0]]); u = (x - m[0])*d[0] + (y - m[1])*d[1]; o = (x - m[0])*out[0] + (y - m[1])*out[1]; e = np.hypot(u/OVAL[0], (z - OVAL[2])/OVAL[1]); near = np.abs(o) < .7; front = y < -13.
    if bad == 'oval': keep &= ~(near & (e < 1.4) & (o > .06))
    if bad == 'pillars': keep &= ~(front & (z > 7.3) & (z < 8.2) & (y < -13.75))
    if bad == 'shops': keep &= ~(at('Glass') & front)
    if bad == 'bays': keep &= ~(at('Glazing') & (y < -14.2))
    if bad == 'windows': keep &= ~(at('Glazing') & (x > 13.) & (z > 20.) & (z < 26.))
    if bad == 'balcony': keep &= ~(near & (o > .1) & (z > 5.) & (z < 6.2))
    g = float(size[keep & at('Glass') & near & (e < 1.1) & (n2*n2 < .1)].sum()); r = float(size[keep & near & (e > .95) & (e < 1.4) & (o > .06)].sum()); say(g > 5. and r > 2.5, f'the oval window has {g:.1f} m2 of glass and a frame of {r:.1f} m2')
    q = [int((keep & front & (y < -13.75) & (z > 7.3) & (z < 8.2) & (np.abs(x + 12.4 - v) < .6)).sum()) for v in (.5, 6.3, 10.2, 13.76, 17.66, 23.46)]; say(min(q) > 500, f'carved heads on six pillars, {min(q)} triangles or more'); s = float(size[keep & at('Glass') & front & (n1 < -.9)].sum()); say(s > 25., f'shop glass to Tolstoy street, {s:.0f} m2')
    w = float(size[keep & at('Glazing') & (y < -14.2)].sum()); say(w > 100., f'glass of the stone bays, {w:.0f} m2'); Z = [BASE + k*HIGH for k in range(FLOORS)]; c = [int((keep & at('Glazing') & (x > 13.) & (z > v) & (z < v + HIGH)).sum()) for v in Z]; say(min(c) >= 60, f'windows on every floor of the round end, at least {min(c)} triangles')
    i = int((keep & near & (o > .1) & (z > 5.) & (z < 6.2)).sum()); say(i > 300, f'a small balcony over the oval window ({i} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-17., -13., .1), (17., 13.4, 43.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
