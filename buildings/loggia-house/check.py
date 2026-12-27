"""Is LoggiaHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/LoggiaHouse.glb [hit=<dir>/LoggiaHouseHit.glb] [measure=1] [own=1] [spoil=columns|arches|balusters|bigarches|attic|glassfloor|shops|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, FLOOR, HIGH, F as ROWS, YF, YW, W, END, MID, ARCADE, BAY, BELT
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'floors': (12., 20.), 'roof edge': (22.4, 22.9)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(56, 1.6, 24) + check.ring(80, 40., 12, .2) + [(x, -20., 1.6) for x in (-24., -8., 8., 24.)] + [(x, -11., 1.6) for x in (-15., 2., 16.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    C = [s*v for s in (-1, 1) for v in (W - 1., END + 1., MID - 1., MID - 5.2)]; A = [v for v in ARCADE if v]; R = [s*(MID + (k + .5)*BAY) for s in (-1, 1) for k in range(3)]; stone = at('HeroStone')
    if bad == 'columns': keep &= ~(stone & (np.abs(x - W + 1.) < .8) & (y < YW - .3) & (z < BELT - .2))
    if bad == 'arches': keep &= ~(at('Glass') & (z > 5.) & (x > 15.) & (x < 22.))
    if bad == 'balusters': keep &= ~(stone & (np.abs(x - R[1]) < 2.2) & (z > ROWS[2]) & (z < ROWS[2] + 1.) & (y > YW - .1) & (y < YW + .3))
    if bad == 'bigarches': keep &= ~(stone & (x > .8) & (x < MID - .6) & (z > 19.) & (z < 21.3) & (y < YF - .05))
    if bad == 'attic': keep &= ~((z > EAVE + 1.3) & (np.abs(x) > END))
    if bad == 'glassfloor': keep &= ~(at('Glazing') & (z > EAVE + .1))
    if bad == 'shops': keep &= ~(at('Glass') & (z < 4.) & (x < 0))
    c = [int((keep & stone & (np.abs(x - v) < .8) & (y < YW - .3) & (z < BELT - .2) & (z > .1)).sum()) for v in C]; say(min(c) > 200, f'{len(C)} giant round columns, at least {min(c)} triangles each')
    g = [float(size[keep & at('Glass') & (np.abs(x - v) < 1.8) & (z > 5.) & (n1 < -.9)].sum()) for v in A]; q = [float(size[keep & at('Glass') & (np.abs(x - v) < 1.8) & (z < 4.) & (n1 < -.9)].sum()) for v in A]; say(min(g) > 5., f'glass in {len(A)} arches, at least {min(g):.1f} m2'); say(min(q) > 8., f'glass in {len(A)} shops, at least {min(q):.1f} m2')
    r = [int((keep & stone & (np.abs(x - v) < 2.2) & (z > f) & (z < f + 1.) & (y > YW - .1) & (y < YW + .3)).sum()) for v in R for f in ROWS[1:]]; say(min(r) > 900, f'baluster rails in the loggias, at least {min(r)} triangles')
    a = [int((keep & stone & (s*x > .8) & (s*x < MID - .6) & (z > 19.) & (z < 21.3) & (y < YF - .05)).sum()) for s in (-1, 1)]; say(min(a) > 150, f'two high arches in the middle block, at least {min(a)} triangles')
    e = [int((keep & (np.abs(x - v) < 1.8) & (z > EAVE + 1.3)).sum()) for v in (3.25 - W, W - 3.25, -3.1, 3.1)]; say(min(e) > 150, f'four round attic windows, at least {min(e)} triangles'); k = float(size[keep & at('Glazing') & (z > EAVE + .1) & (n1 < -.9) & (y > YW)].sum()); say(k > 60., f'the glass floor behind the edge, {k:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-31.4, -8., .1), (31.4, 6.6, 26.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
