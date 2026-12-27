"""Is AvenueArcades.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/AvenueArcades.glb [hit=<dir>/AvenueArcadesHit.glb] [measure=1] [own=1] [spoil=shops|loggia|tiny|iron|belt|eave|windows|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F2, F3, F4, F5, WALL, EAVE, W, D, KINDS, P as P1
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (.7, 3.), 'floors': (4.5, 18.), 'roof edge': (19., 19.3)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(50, 1.6, 24) + check.ring(70, 38., 12, .2) + [(x, -15., 1.6) for x in (-28., -14., 0., 14., 28.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, front = at('HeroStone'), y < -D + .5; X = {k: [-W + (i + .5)*P1 for i, q in enumerate(KINDS) if q == k] for k in 'AMD'}
    if bad == 'shops': keep &= ~(at('Glass') & (np.abs(x - X['M'][2]) < 1.3))
    if bad == 'loggia': keep &= ~(at('Glazing') & (y < -D + 1.8) & (np.abs(x - X['M'][0]) < 1.4) & (z > F4) & (z < F5))
    if bad == 'tiny': keep &= ~(stone & (np.abs(x - X['M'][1]) < 1.) & (y < -D - .35) & (z > F2) & (z < F3 - .5))
    if bad == 'iron': keep &= ~(at('HeroPaint') & (np.abs(x - X['A'][3]) < 1.4) & (y < -D - .5) & (z > F5))
    if bad == 'belt': keep &= ~(stone & (y < -D - .1) & (z > F3 - .4) & (z < F3 + .02) & (n1 < -.9))
    if bad == 'eave': keep &= ~(stone & (y < -D - .3) & (z > WALL - .1))
    if bad == 'windows': keep &= ~(at('Glazing') & (y > D - .5) & (z > F5))
    g = [float(size[keep & at('Glass') & (np.abs(x - v) < 1.3) & (n1 < -.9)].sum()) for v in X['A'] + X['M']]; say(min(g) > 4., f'glass in each of the {len(g)} pointed arches, at least {min(g):.1f} m2'); l = [int((keep & at('Glazing') & (y < -D + 1.8) & (np.abs(x - v) < 1.4) & (z > f) & (z < f + 3.3)).sum()) for v in X['M'] for f in (F3, F4)]; say(min(l) >= 6, f'glass in both floors of each loggia, at least {min(l)} triangles')
    q = [int((keep & stone & (np.abs(x - v) < 1.) & (y < -D - .35) & (z > F2) & (z < F3 - .5)).sum()) for v in X['M']]; say(min(q) > 60, f'a tiny round balcony over each middle arch, at least {min(q)} triangles'); r = [int((keep & at('HeroPaint') & (np.abs(x - v) < 1.4) & (y < -D - .5) & (z > f) & (z < f + 1.1)).sum()) for v in X['A'] for f in (F3, F4, F5)]; say(min(r) > 80, f'{len(r)} iron balconies, at least {min(r)} triangles each')
    k = float(size[keep & stone & (y < -D - .1) & (z > F3 - .4) & (z < F3 + .02) & (n1 < -.9)].sum()); say(k > 8., f'the red belt, {k:.0f} m2'); e = float(size[keep & stone & (y < -D - .3) & (z > WALL - .1)].sum()); say(e > 30., f'the red eave, {e:.0f} m2'); w = [int((keep & at('Glazing') & (y > D - .5) & (z > f) & (z < f + 3.3)).sum()) for f in (F2, F3, F4, F5)]; say(min(w) >= 19*12, f'windows on the yard side, at least {min(w)} triangles a floor')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-W - 1., -D - 1.3, .1), (W + 1., D + 1.2, 21.7)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
