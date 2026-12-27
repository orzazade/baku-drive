"""Is ShellHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ShellHouse.glb [hit=<dir>/ShellHouseHit.glb] [measure=1] [own=1] [spoil=shells|core|porthole|windows|columns|shops|south|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F as ROWS, HIGH, SLAB, XN, XS, XC, YF, YB, CORE, RC, SHELL, RS, TOP
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'floors': (6., 15.), 'roof edge': (20.35, 20.65)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(56, 1.6, 24) + check.ring(80, 42., 12, .2) + [(x, -22., 1.6) for x in (-20., 0., 20.)] + [(34., -14., 1.6), (30., 8., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone = at('HeroStone'); rr = np.hypot(x - SHELL[0], y - SHELL[1]); band = stone & (np.abs(rr - RS) < .06) & (x > SHELL[0]); front = (y < YF + .5) & (x < XC)
    if bad == 'shells': keep &= ~(band & (z > ROWS[2] - .5) & (z < ROWS[2] + 1.1))
    if bad == 'core': keep &= ~(stone & (np.abs(np.hypot(x - CORE[0], y - CORE[1]) - RC) < .06) & (x > CORE[0]) & (z > ROWS[3] + 1.))
    if bad == 'porthole': keep &= ~(at('Glazing') & (np.abs(x - XC - 3.9) < 1.) & (y < -7.) & (z > ROWS[3] + 2.))
    if bad == 'windows': keep &= ~(at('Glazing') & front & (z > ROWS[1]) & (z < ROWS[2]))
    if bad == 'columns': keep &= ~(stone & (y < YF + 1.3) & (z > .5) & (z < SLAB - .6) & (x > -10.) & (x < 0.))
    if bad == 'shops': keep &= ~at('Glass')
    if bad == 'south': keep &= ~(at('Glazing') & (x > XS - .4) & (x < XS) & (z > ROWS[3]))
    a = [float(size[keep & band & (z > f - .5) & (z < f + 1.1)].sum()) for f in ROWS]; say(min(a) > 14., f'four round balconies at the corner, at least {min(a):.0f} m2 of stone each'); c = float(size[keep & stone & (np.abs(np.hypot(x - CORE[0], y - CORE[1]) - RC) < .06) & (x > CORE[0]) & (z > ROWS[3] + 1.)].sum()); say(c > 25., f'the rounded wall on top, {c:.0f} m2')
    p = float(size[keep & at('Glazing') & (np.abs(x - XC - 3.9) < 1.) & (y < -7.) & (z > ROWS[3] + 2.)].sum()); say(p > 1.5, f'its eight-sided window, {p:.1f} m2'); w = [float(size[keep & at('Glazing') & front & (n1 < -.9) & (z > f) & (z < f + HIGH)].sum()) for f in ROWS]; say(min(w) > 35., f'windows in the long front on each floor, at least {min(w):.0f} m2')
    q = [int((keep & stone & (np.abs(x - v) < .4) & (y < YF + 1.3) & (y > YF + .4) & (z > .5) & (z < SLAB - .6)).sum()) for v in [XN + min(max(i*(XC - XN)/7, .75), XC - XN - .1) for i in range(8)]]; say(min(q) > 20, f'eight round columns before the shops, at least {min(q)} triangles each')
    g = float(size[keep & at('Glass') & (n1 < -.9)].sum()); say(g > 90., f'glass of the shops, {g:.0f} m2'); e = float(size[keep & at('Glazing') & (x > XS - .4) & (x < XS) & (z > ROWS[3]) & (n0 > .9)].sum()); say(e > 15., f'windows along the top of the south wall, {e:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-28.4, -10.1, .1), (28.1, 9.8, 22.6)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
