"""Is ArcadeTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArcadeTower.glb [hit=<dir>/ArcadeTowerHit.glb] [measure=1] [own=1] [spoil=shops|green|ropes|bays|balconies|windows|overhang|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, DECK, HIGH, N as FLOORS, W, D, OVER
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'arcade': (2.2, 8.), 'flats': (20., 50.), 'roof edge': (59.0, 59.5)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(72, 1.6, 24) + check.ring(125, 70., 12, .2) + [(x, -D - 4., 1.6) for x in (-30., -14., 2., 18., 32.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    front = y < -D + .7
    if bad == 'shops': keep &= ~(at('Glass') & (z < 3.6) & (x > 0))
    if bad == 'green': keep &= ~(at('Glass') & (z > 4.8) & (z < 9.4) & (np.abs(x) < 9.))
    if bad == 'ropes': keep &= ~(at('HeroStone') & (y < -D - .1) & (z > 2.3) & (z < 8.6))
    if bad == 'bays': keep &= ~(at('Glazing') & (y < -D - 1.) & (x > 0))
    if bad == 'balconies': keep &= ~(at('HeroStone') & (y < -D - .6) & (z > 30.) & (z < 33.))
    if bad == 'windows': keep &= ~(at('Glazing') & (z > 40.) & (z < 43.))
    if bad == 'overhang': keep &= ~((n2 < -.9) & (y < -D - .1) & (z > DECK - .5) & (z < DECK + .3))
    f = keep & at('Glass') & (n1 < -.9) & front; g = [[float(size[f & (z < 3.6 if low else z > 4.8) & (np.abs(x - m) < 1.4)].sum()) for m in (-33.8, -28.8, -23.8, -19.3, -15.3, -11.3, -7.3, -2.65, 2.65, 7.3, 11.3, 15.3, 19.3, 23.8, 28.8, 33.8)] for low in (1, 0)]; say(min(g[0]) > 6.5, f'16 shops along the street, {min(g[0]):.1f} m2 of glass or more in each'); say(min(g[1]) > 11., f'high green glass over each shop, {min(g[1]):.1f} m2 or more')
    r = int((keep & at('HeroStone') & (y < -D - .1) & (z > 2.3) & (z < 8.6) & (np.abs(n2) > .15) & (np.abs(n2) < .8)).sum()); say(r > 9000, f'twisted columns along the street ({r:,} slanting triangles)')
    b = [float(size[keep & at('Glazing') & (n1 < -.9) & (y < -D - 1.) & (x*s > 0)].sum()) for s in (-1, 1)]; say(min(b) > 330., f'two bays of glass, {b[0]:.0f} and {b[1]:.0f} m2')
    Z = [DECK + k*HIGH for k in range(FLOORS)]; q = [float(size[keep & at('HeroStone') & (n1 < -.9) & (y < -D - .6) & (z > v) & (z < v + 1.1)].sum()) for v in Z]; say(min(q) > 14., f'balconies on {sum(v > 14 for v in q)} of {FLOORS} floors, {min(q):.0f} m2 or more')
    e = [int((keep & at('Glazing') & (z > v) & (z < v + HIGH)).sum()) for v in Z]; say(min(e) > 300, f'glass on every floor, at least {min(e)} triangles'); o = float(size[keep & (n2 < -.9) & (y < -D - .1) & (z > DECK - .5) & (z < DECK + .3)].sum()); say(o > 40., f'the overhang has an underside, {o:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'arcade' in LINES else {}, EYES, ((-W, -D, .1), (W, D, 58.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
