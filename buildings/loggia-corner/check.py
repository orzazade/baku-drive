"""Is LoggiaCorner.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/LoggiaCorner.glb [hit=<dir>/LoggiaCornerHit.glb] [measure=1] [own=1] [spoil=windows|shops|loggias|balconies|bay|arch|cornice|columns|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F2, F3, F4, F5, F6, WALL, EAVE, W, D, WX, WY, BACK, END
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'halls': (.8, 3.6), 'floors': (5., 21.), 'roof edge': (23.4, 23.52)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(56, 1.6, 24) + check.ring(76, 42., 12, .2) + [(x, -33., 1.6) for x in (-14., 0., 14.)] + [(-26., y, 1.6) for y in (-12., 4., 18.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, paint = at('HeroStone'), at('HeroPaint'); Y0 = -D + BACK; LM = [-W + END + 10.2*i + 2.1 + 1.55 + 2.9*j for i in range(3) for j in (0, 1)]; WM = [-W + END + 10.2*i + v for i in range(3) for v in (1.05, 9.15)]; BX, AX = -W + 2.55, -W + 6.2
    if bad == 'windows': keep &= ~(at('Glazing') & (np.abs(x - WM[2]) < .6) & (y < Y0 + .5) & (z > F4) & (z < F5))
    if bad == 'shops': keep &= ~(at('Glass') & (y < -8) & (x > W - 6.))
    if bad == 'loggias': keep &= ~(at('Glazing') & (np.abs(x - LM[3]) < 1.) & (y > Y0 + 1.) & (y < Y0 + 2.) & (z > F6))
    if bad == 'balconies': keep &= ~(paint & (np.abs(x - LM[2]) < 1.4) & (y < Y0 - .3) & (z > F4) & (z < F5))
    if bad == 'bay': keep &= ~(at('Glazing') & (np.abs(x - BX) < 1.5) & (y < -D - .2))
    if bad == 'arch': keep &= ~(at('Glazing') & (np.abs(x - AX) < 1.) & (y > -D + 1.) & (y < -D + 2.))
    if bad == 'cornice': keep &= ~(stone & (y < Y0 - .2) & (z > F6 - 1.) & (z < F6 - .1) & (x > -W + END))
    if bad == 'columns': keep &= ~(stone & (y > Y0 - .25) & (y < Y0 + .06) & (z > F6 + .5) & (z < WALL - .5) & (np.abs(n2) < .3) & (np.abs(n0) > .05) & (np.abs(n0) < .97))
    g = [int((keep & at('Glazing') & (np.abs(x - v) < .6) & (y < Y0 + .5) & (z > f) & (z < f + 3.)).sum()) for v in WM for f in (F2, F3, F4, F5, F6)]; say(min(g) >= 6, f'{len(g)} plain windows on the long part, at least {min(g)} triangles each'); l = [int((keep & at('Glazing') & (np.abs(x - v) < 1.) & (y > Y0 + 1.) & (y < Y0 + 2.) & (z > f) & (z < f + 2.6)).sum()) for v in LM for f in (F3, F4, F5, F6)]; say(min(l) >= 6, f'{len(l)} loggias with a door behind, at least {min(l)} triangles each')
    r = [int((keep & paint & (np.abs(x - v) < 1.4) & (y < Y0 - .3) & (z > f) & (z < f + 1.1)).sum()) for v in LM for f in (F3, F4, F5)]; say(min(r) > 100, f'{len(r)} rounded balconies, at least {min(r)} triangles each'); s = float(size[keep & at('Glass') & (n1 < -.9)].sum()); say(s > 75., f'glass of the shops on the avenue, {s:.0f} m2')
    b = float(size[keep & at('Glazing') & (np.abs(x - BX) < 1.5) & (y < -D - .2)].sum()); say(b > 15., f'glass of the bay, {b:.0f} m2'); a = [int((keep & at('Glazing') & (np.abs(x - AX) < 1.) & (y > -D + 1.) & (y < -D + 2.) & (z > f) & (z < f + 2.6)).sum()) for f in (F3, F4, F5, F6)]; say(min(a) >= 6, f'the high arched loggia, at least {min(a)} triangles a floor')
    k = float(size[keep & stone & (y < Y0 - .2) & (z > F6 - 1.) & (z < F6 - .1) & (x > -W + END)].sum()); say(k > 15., f'the cornice with teeth over the fifth floor, {k:.0f} m2'); q = int((keep & stone & (y > Y0 - .25) & (y < Y0 + .06) & (z > F6 + .5) & (z < WALL - .5) & (np.abs(n2) < .3) & (np.abs(n0) > .05) & (np.abs(n0) < .97)).sum()); say(q > 80, f'thin columns on the sixth floor ({q} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-W - 1.6, -D - 1.6, .1), (W + 1.6, D + 1.2, 24.6)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
