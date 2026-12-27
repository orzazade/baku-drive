"""Is BowedTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BowedTower.glb [hit=<dir>/BowedTowerHit.glb] [measure=1] [own=1] [spoil=shops|windows|balconies|bays|roof|steps|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, SHOP, HIGH, N as FLOORS, X, D, BOW, M as MID, TALL
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.3, -.5), 'shops': (1., 3.3), 'flats': (12., 38.), 'lower edge': (41.2, 41.9), 'upper edge': (44.3, 45.)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(58, 1.6, 24) + check.ring(100, 60., 12, .2) + [(-26., y, 1.6) for y in (-8., 0., 8.)] + [(x, -D - 8., 1.6) for x in (-10., 0., 10.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    if bad == 'shops': keep &= ~(at('Glass') & (x < -X))
    if bad == 'windows': keep &= ~(at('Glazing') & (x < -X) & (z > 20.) & (z < 24.))
    if bad == 'balconies': keep &= ~(at('HeroPaint') & (x < -X - 1.) & (z > 30.) & (z < 34.) & (n0 < -.3))
    if bad == 'bays': keep &= ~((y < -D - .2) & (z > 10.) & (np.abs(np.abs(x) - 5.3) < 1.3))
    if bad == 'roof': keep &= ~at('HeroRoof')
    if bad == 'steps': keep &= ~(at('HeroStep') & (n2 > .9))
    g = [float(size[keep & at('Glass') & q].sum()) for q in ((x < -X) & (n0 < -.5), (y < 1 - D) & (n1 < -.9), (y > D - 1) & (n1 > .9), (x > X) & (n0 > .5))]; say(min(g) > 20., f'shop glass on all four sides, at least {min(g):.0f} m2')
    Z = [SHOP + k*HIGH for k in range(FLOORS)]; w = [int((keep & at('Glazing') & (x < -X + .5) & (n0 < -.5) & (z > v) & (z < v + HIGH)).sum()) for v in Z]; say(min(w) >= 8, f'windows on {sum(v >= 8 for v in w)} of {FLOORS} floors of the round end')
    f = [float(size[keep & at('HeroPaint') & (x < -X - .8) & (n0 < -.5) & (z > v) & (z < v + .95)].sum()) for v in Z]; say(min(f) > 9., f'parapets on {sum(v > 9. for v in f)} of {FLOORS} floors of the round end, {min(f):.0f} m2 or more')
    a = float(size[keep & (y < -D - .2) & (z > SHOP + .5) & (np.abs(np.abs(x) - 5.3) < 1.3) & (np.abs(n0) > .3)].sum()); say(a > 120., f'bay windows with slanting faces on the long side, {a:.0f} m2')
    r = float(size[keep & at('HeroRoof') & (n2 > .3)].sum()); say(r > 180., f'red roof over the middle, {r:.0f} m2'); h = [round(float(v), 2) for v in np.unique(np.round(z[keep & at('HeroStep') & (n2 > .9) & (x < -X)], 2))]; say(len(h) >= 4, f'steps at the round end at {h}')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'shops' in LINES else {}, EYES, ((-X - BOW, -D, .1), (X + BOW, D, 41.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
