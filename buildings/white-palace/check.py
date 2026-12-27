"""Is WhitePalace.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WhitePalace.glb [hit=<dir>/WhitePalaceHit.glb] [measure=1] [own=1] [spoil=hall|bays|gold|arches|rails|gables|terrace|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, TER, F as ROWS, W, D, places
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'hall': (1., 6.4), 'smooth floors': (9.6, 17.), 'grooved floors': (19., 27.), 'roof edge': (35.7, 36.05)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(80, 1.6, 24) + check.ring(120, 70., 12, .2) + [(x, -D - 9., 1.6) for x in (-28., -14., 0., 14., 28.)] + [(0., 0., 60.), (-8., 6., 45.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    Mp, Mt, w = places(2*W); front = y < -D + .8
    if bad == 'hall': keep &= ~(at('Glass') & front & (x > 0))
    if bad == 'bays': keep &= ~((y < -D - 1.) & (z > 9.5) & (z < 17.5) & (np.abs(x) < 4.))
    if bad == 'gold': keep &= ~(at('HeroMetal') & (z > 9.))
    if bad == 'arches': keep &= ~(at('Glazing') & (y > -D + 1.) & (y < -D + 3.) & (z > ROWS[6]))
    if bad == 'rails': keep &= ~(at('HeroPaint') & (y < -D - .1) & (z > ROWS[4]) & (z < ROWS[5]))
    if bad == 'gables': keep &= ~(z > EAVE + .9)
    if bad == 'terrace': keep &= ~((y < -D - .2) & (n2 < -.9) & (z > 7.) & (z < 7.8))
    X = np.array([-W + m for m in Mp]); V = np.array([-W + m for m in Mt]); s = lambda q, v, r: [float(size[q & (np.abs(x - m) < r)].sum()) for m in v]
    a = s(keep & at('Glass') & front & (n1 < -.9), np.r_[X, V], 4.4); say(min(a) > 24., f'high glass of the hall in all nine parts of the front, {min(a):.0f} m2 or more')
    b = s(keep & (y < -D - 1.) & (z > 9.5) & (z < 17.5), X[::2], 3.3); say(min(b) > 25., f'three round bays on the front, {min(b):.0f} m2 or more'); g = s(keep & at('HeroMetal') & (y < -D - .3) & (z > 9.), X[::2], 3.3); say(min(g) > 5., f'golden panels in each, {min(g):.1f} m2 or more')
    c = s(keep & at('Glazing') & (y > -D + 1.) & (y < -D + 3.) & (z > ROWS[6]) & (n1 < -.9), V, 3.); say(min(c) > 8., f'rooms behind the four big arches, {min(c):.0f} m2 of glass or more')
    r = [int((keep & at('HeroPaint') & (y < -D - .1) & (z > ROWS[k]) & (z < ROWS[k + 1])).sum()) for k in (1, 2, 3, 4, 5)]; say(min(r) > 400, f'iron rails on five floors, at least {min(r)} triangles'); e = s(keep & (z > EAVE + .9) & (y < -D + .6), X, 3.); say(min(e) > 3., f'five curved gables, {min(e):.1f} m2 or more')
    q = float(size[keep & (y < -D - .2) & (n2 < -.9) & (z > 7.) & (z < 7.8)].sum()); say(q > 100., f'the terrace has an underside, {q:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'hall' in LINES else {}, EYES, ((-W, -D, .1), (W, D, 35.4)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
