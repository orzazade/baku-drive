"""Is BrickPair.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BrickPair.glb [hit=<dir>/BrickPairHit.glb] [measure=1] [own=1] [spoil=windows|rails|balconies|corner|shops|gate|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, HIGH, N as FLOORS, Z as FLOOR, YF, X0, X1
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'floors': (12., 48.), 'roof edge': (50.6, 50.9)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(80, 1.6, 24) + check.ring(120, 70., 12, .2) + [(x, -24., 1.6) for x in (-42., -20., 0., 20., 42.)] + [(54., -20., 1.6), (-54., -20., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    front = (y > YF - .3) & (y < YF + .1) & (n1 < -.9); B = [s*v for s in (-1, 1) for v in (X0 + 12.65, X0 + 28.05)]; W = [s*v for s in (-1, 1) for v in (X0 + 2.4, X0 + 18.2, X0 + 22.5)]
    if bad == 'windows': keep &= ~(at('Glazing') & (z > 20.) & (z < 24.) & (y < YF + .5))
    if bad == 'rails': keep &= ~(at('HeroPaint') & (x < 0) & (y < YF - .2) & (y > YF - .3) & (z > 10.) & (z < 30.))
    if bad == 'balconies': keep &= ~(at('HeroStone') & (y < YF - .6) & (np.abs(x - 20.65) < 3.6) & (z > 18.) & (z < 26.))
    if bad == 'corner': keep &= ~(at('HeroStone') & (x < -X1 + 3.) & ((x < -X1 - .1) | (y < YF - .2)) & (z > 20.) & (z < 24.))
    if bad == 'shops': keep &= ~(at('Glass') & (x > 0))
    if bad == 'gate': keep &= ~(at('HeroPaint') & (np.abs(x) < 1.6) & (z < 3.7) & (y < YF + 1.))
    g = [int((keep & at('Glazing') & (y < YF + .5) & (z > f) & (z < f + HIGH)).sum()) for f in FLOOR]; say(min(g) >= 10*2, f'windows in the front on each of {FLOORS} floors, at least {min(g)} triangles')
    r = [int((keep & at('HeroPaint') & (np.abs(x - v) < 1.1) & (y < YF - .2) & (y > YF - .3) & (z > f) & (z < f + 1.4)).sum()) for v in W for f in FLOOR[1:]]; say(min(r) > 60, f'an iron rail before each French window, at least {min(r)} triangles')
    q = [float(size[keep & at('HeroStone') & (np.abs(x - v) < 3.5) & (y < YF - .6) & (n1 < -.9) & (z > f - .4) & (z < f + 1.)].sum()) for v in B for f in FLOOR]; say(min(q) > 6., f'a stone balcony on each floor in four strips, {min(q):.1f} m2 or more')
    c = [float(size[keep & at('HeroStone') & (s*x > X1 - 3.) & (y < YF + 3.) & ((s*x > X1 + .1) | (y < YF - .2)) & (z > f - .4) & (z < f + 1.)].sum()) for s in (-1, 1) for f in FLOOR]; say(min(c) > 6., f'round balconies at both outer corners, {min(c):.1f} m2 or more')
    a = [float(size[keep & at('Glass') & (s*x > X0) & (y < YF + .6) & (n1 < -.9)].sum()) for s in (-1, 1)]; say(min(a) > 90., f'glass of the shops, {min(a):.0f} m2 or more on each block'); k = int((keep & at('HeroPaint') & (np.abs(x) < 1.6) & (z < 3.7) & (y < YF + 1.)).sum()); say(k > 120, f'the iron gate between the blocks ({k} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-50.6, -16.1, .1), (50.6, 20.6, 54.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
