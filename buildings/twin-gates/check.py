"""Is TwinGates.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TwinGates.glb [hit=<dir>/TwinGatesHit.glb] [measure=1] [own=1] [spoil=windows|shops|columns|carved|arches|iron|gates|cornice|ends|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F2, F3, F4, F5, WALL, EAVE, W, Y0, Y1, WX, WY, GATES, GW, PARTS, HALF
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'halls': (.8, 3.5), 'floors': (5.2, 18.), 'roof edge': (19.55, 19.65)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(105, 1.6, 24) + check.ring(120, 50., 12, .2) + [(x, -30., 1.6) for x in (-60., -40., -10., 10., 50.)] + [(v, w, 1.6) for v in GATES for w in (-26., 6.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone = at('HeroStone'); U = []
    for i, (a, q) in enumerate(PARTS):
        e = PARTS[i + 1][0] if i + 1 < len(PARTS) else W
        if q != 'G': U += [(a + (j + .5)*(e - a)/len(q), k) for j, k in enumerate(q)]
    front = (y < Y0 + .5); AX = [v for v, k in U if k == 'A']; SX = [v for v, k in U if k != 'A']; BX = [v for v, k in U if k == 'b']
    if bad == 'windows': keep &= ~(at('Glazing') & front & (np.abs(x - U[9][0]) < .8) & (z > F5))
    if bad == 'shops': keep &= ~(at('Glass') & (np.abs(x - SX[6]) < 1.3))
    if bad == 'columns': keep &= ~(stone & (y < Y0 - .2) & (y > Y0 - .45) & (z > 1.) & (z < 3.4) & (x > 0))
    if bad == 'carved': keep &= ~(stone & (np.abs(x - AX[2]) < 1.6) & (y < Y0 - .6) & (z > F3) & (z < F3 + 1.))
    if bad == 'arches': keep &= ~(stone & (np.abs(x - AX[1]) < 1.1) & (y < Y0) & (z > F4 + 2.1) & (z < F4 + 3.2))
    if bad == 'iron': keep &= ~(at('HeroPaint') & (np.abs(x - BX[3]) < 1.2) & (y < Y0 - .4) & (z > F4))
    if bad == 'gates': keep &= ~(stone & (np.abs(x - GATES[1]) < GW/2 + .05) & (y > Y0 + 1.) & (y < Y1 - 1.) & (z > 1.))
    if bad == 'cornice': keep &= ~(stone & (y < Y0 - .5) & (z > WALL + .4))
    if bad == 'ends': keep &= ~(at('Glazing') & (x < -W + .5) & (z > F3))
    g = [int((keep & at('Glazing') & front & (np.abs(x - v) < .8) & (z > f) & (z < f + 3.2)).sum()) for v, _ in U for f in (F2, F3, F4, F5)]; say(min(g) >= 6, f'{len(g)} windows on the avenue, at least {min(g)} triangles each'); s = [float(size[keep & at('Glass') & (np.abs(x - v) < 1.3) & (n1 < -.9)].sum()) for v in SX]; say(min(s) > 7., f'{len(s)} shop windows, at least {min(s):.1f} m2 each')
    c = [int((keep & stone & (np.abs(x - (p[0] + q[0])/2) < .45) & (y < Y0 - .2) & (y > Y0 - .45) & (z > 1.) & (z < 3.3)).sum()) for p, q in zip(U, U[1:]) if q[0] - p[0] < 4.]; say(min(c) >= 6, f'{len(c)} round columns, at least {min(c)} triangles each'); r = [int((keep & stone & (np.abs(x - v) < 1.6) & (y < Y0 - .6) & (z > F3) & (z < F3 + 1.)).sum()) for v in AX]; say(min(r) > 100, f'{len(r)} carved stone balconies on the third floor, at least {min(r)} triangles each'); a = [int((keep & stone & (np.abs(x - v) < 1.1) & (y < Y0) & (z > F4 + 2.1) & (z < F4 + 3.2)).sum()) for v in AX]; say(min(a) > 60, f'round arches over them, at least {min(a)} triangles each')
    i = [int((keep & at('HeroPaint') & (np.abs(x - v) < 1.2) & (y < Y0 - .4) & (z > f) & (z < f + 1.1)).sum()) for v in BX for f in (F2, F3, F4)]; say(min(i) > 80, f'{len(i)} small iron balconies, at least {min(i)} triangles each'); t2 = [float(size[keep & stone & (np.abs(x - v) < GW/2 + .05) & (y > Y0 + 1.) & (y < Y1 - 1.) & (z > 1.)].sum()) for v in GATES]; say(min(t2) > 120., f'walls and vault of both gates, {min(t2):.0f} m2 and more'); free = int(sum(((np.abs(x - v) < 2.1) & (y < Y1 + 1.) & (z > .02) & (z < 3.4)).sum() for v in GATES)); say(free == 0, f'nothing stands in the gates ({free} triangles)')
    k = float(size[keep & stone & (y < Y0 - .5) & (z > WALL + .4)].sum()); say(k > 120., f'the deep cornice, {k:.0f} m2'); e = int((keep & at('Glazing') & (x < -W + .5) & (z > F3)).sum()); say(e > 90, f'windows on the south end ({e} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-W - 1.4, -19.3, .1), (W + 1.4, 19.2, 22.2)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
