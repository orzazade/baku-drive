"""Is HoneyRow.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HoneyRow.glb [hit=<dir>/HoneyRowHit.glb] [measure=1] [own=1] [spoil=arches|balconies|rails|gables|windows|glass|ledge|back|roof|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import BAYS, W, D, F1, F2, F3, EAVE, RIDGE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (1., 1.05), 'second': (8., 8.02), 'roof': (15., 15.2)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = [(-24., -34., 1.9), (3., -19., 1.7), (0., -52., 8.), (34., 40., 26.), (-34., 40., 26.), (30., -30., 2.), (0., 24., 3.), (40., 0., 6.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone = at('Glazing'), at('Glass'), at('HeroStone'); left, right = x < 0, x > 0; B = [-W + m for k, m in BAYS if k == 'B']; R = [-W + m for k, m in BAYS if k == 'N']; iron = at('HeroPaint') & (y < -D - .1)
    if bad == 'arches': keep &= ~(stone & (z < 3.3) & (z > .2) & (n1 < -.9) & (y < -D - .04) & right)
    if bad == 'balconies': keep &= ~(stone & (y < -D - .3) & (abs(x - B[2]) < 1.9) & (z > F2 - .9) & (z < F2 + .1))
    if bad == 'rails': keep &= ~(iron & (abs(x - B[4]) < 1.9) & (z > F3))
    if bad == 'gables': keep &= ~(stone & (y < -D - .2) & (abs(x - R[1]) < 1.75) & (z > 7.4) & (z < 9.8))
    if bad == 'windows': keep &= ~(g & (y < -D) | g & (y < -D + .3) & (z > F2) & (z < F3) & left)
    if bad == 'glass': keep &= ~(gl & left)
    if bad == 'ledge': keep &= ~(stone & (y < -D - .2) & (z > F3 - .25) & (z < F3 - .05) & (abs(x) < 23.) & (n1 < -.9))
    if bad == 'back': keep &= ~(g & (y > D - .3) & (z > F3))
    if bad == 'roof': keep &= ~(at('HeroRoof') & (n1 > .1))
    a = [float(size[keep & stone & (z < 3.3) & (z > .2) & (n1 < -.9) & (y < -D - .04) & s].sum()) for s in (left, right)]; say(min(a) > 8., f'stone frames round the shop arches, at least {min(a):.0f} m2 in each half'); o = [float(size[keep & stone & (y < -D - .3) & (abs(x - m) < 1.9) & (z > f - .9) & (z < f + .1)].sum()) for m in B for f in (F1, F2, F3)]; say(min(o) > 8., f'stone of eighteen balconies, at least {min(o):.0f} m2 each')
    r = [float(size[keep & iron & (abs(x - m) < 1.9) & (z > f) & (z < f + 1.2)].sum()) for m in B for f in (F1, F2, F3)]; say(min(r) > 2., f'iron rails, at least {min(r):.1f} m2 each'); v = [float(size[keep & stone & (y < -D - .2) & (abs(x - m) < 1.75) & (z > 7.4) & (z < 9.8)].sum()) for m in R]; say(min(v) > 5., f'three triangle gables, at least {min(v):.0f} m2 each')
    w = [float(size[keep & g & (y < -D + .3) & (z > f) & (z < f + 2.7) & s].sum()) for f in (F1, F2, F3) for s in (left, right)]; say(min(w) > 15., f'windows of the front, at least {min(w):.0f} m2 in each half of a floor'); q = [float(size[keep & gl & s].sum()) for s in (left, right)]; say(min(q) > 30., f'glass of the shops, at least {min(q):.0f} m2 in each half')
    e = float(size[keep & stone & (y < -D - .2) & (z > F3 - .25) & (z < F3 - .05) & (abs(x) < 23.) & (n1 < -.9)].sum()); say(e > 5., f'ledge under the top floor, {e:.1f} m2'); d = [float(size[keep & g & (y > D - .3) & (z > f) & (z < f + 2.7)].sum()) for f in (F1, F2, F3)]; say(min(d) > 15., f'thirteen windows in every floor at the back, at least {min(d):.0f} m2'); h = [float(size[keep & at('HeroRoof') & (k*n1 > .1) & (n2 > .5)].sum()) for k in (-1, 1)]; say(min(h) > 240., f'both slopes of the roof, at least {min(h):.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof' in LINES else {}, EYES, ((-24., -8., -5.), (24., 7., 18.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
