"""Is SootyHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SootyHouse.glb [hit=<dir>/SootyHouseHit.glb] [measure=1] [own=1] [spoil=windows|gables|balconies|arches|towers|gate|belt|shops|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F2, F3, WALL, EAVE, W, D, FRONT, LANE, YARD, INNER
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'halls': (.8, 3.3), 'floors': (5.2, 12.), 'roof edge': (13.38, 13.41)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(75, 1.6, 24) + check.ring(90, 40., 12, .2) + [(x, -28., 1.6) for x in (-36., -18., 0., 18., 36.)] + [(-57., y, 1.6) for y in (-10., 4., 14.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, paint = at('HeroStone'), at('HeroPaint'); PC = 2*W/len(FRONT); U = [-W + (i + .5)*PC for i in range(len(FRONT))]; RX = [U[i] for i, q in enumerate(FRONT) if q == 'R']; TT = [U[i] for i, q in enumerate(FRONT) if q in 'TG']; front = y < -D + .5
    if bad == 'windows': keep &= ~(at('Glazing') & front & (np.abs(x - U[5]) < 1.6) & (z > F3))
    if bad == 'gables': keep &= ~(stone & (np.abs(x - RX[3]) < 1.9) & (y < -D - .15) & (z > WALL - 1.) & (z < WALL - .03))
    if bad == 'balconies': keep &= ~(paint & (np.abs(x - TT[1]) < 1.7) & (y < -D - .3) & (z > F3))
    if bad == 'arches': keep &= ~(stone & (y < -D - .12) & (z > 2.9) & (z < 4.15) & (np.abs(x - U[2]) < 1.7))
    if bad == 'towers': keep &= ~(stone & (z > EAVE + 1.64))
    if bad == 'gate': keep &= ~(paint & (np.abs(x - U[FRONT.index('G')]) < 1.6) & (z < 3.8))
    if bad == 'belt': keep &= ~(stone & (y < -D - .2) & (z > 4.2) & (z < 4.95))
    if bad == 'shops': keep &= ~(at('Glass') & front)
    g = [int((keep & at('Glazing') & front & (np.abs(x - v) < 1.6) & (z > f) & (z < f + 3.2)).sum()) for v in U for f in (F2, F3)]; say(min(g) >= 6, f'windows in all {len(U)} bays on both floors, at least {min(g)} triangles'); r = [int((keep & stone & (np.abs(x - v) < 1.9) & (y < -D - .15) & (z > WALL - 1.) & (z < WALL - .03)).sum()) for v in RX]; say(min(r) > 60, f'{len(r)} small round gables, at least {min(r)} triangles each')
    b = [int((keep & paint & (np.abs(x - v) < 1.7) & (y < -D - .3) & (z > f) & (z < f + 1.2)).sum()) for v in TT for f in (F2, F3)]; say(min(b) > 200, f'iron balconies on both floors at the single doors, at least {min(b)} triangles each'); a = [int((keep & stone & (y < -D - .12) & (z > 2.9) & (z < 4.15) & (np.abs(x - v) < 1.7)).sum()) for v in U]; say(min(a) > 20, f'a low arch of heavy stones in each bay, at least {min(a)} triangles')
    q = int((keep & stone & (z > EAVE + 1.64)).sum()); say(q > 50, f'short towers over the wall ({q} triangles)'); d = float(size[keep & paint & (np.abs(x - U[FRONT.index('G')]) < 1.6) & (z < 3.8) & (n1 < -.9)].sum()); say(d > 10., f'the gate, {d:.0f} m2'); k = float(size[keep & stone & (y < -D - .2) & (z > 4.2) & (z < 4.95)].sum()); say(k > 40., f'the belt over the shops, {k:.0f} m2'); s = float(size[keep & at('Glass') & front & (n1 < -.9)].sum()); say(s > 50., f'shop glass on the avenue, {s:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-W - 1.6, -D - 1.6, .1), (W + 1.2, D + 1.2, 15.6)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
