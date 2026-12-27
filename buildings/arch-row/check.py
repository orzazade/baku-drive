"""Is ArchRow.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArchRow.glb [hit=<dir>/ArchRowHit.glb] [measure=1] [own=1] [spoil=arches|rings|bay|dome|windows|balconies|teeth|cornice|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import X0, X1, Y0, Y1, F1, F2, F3, F4, EAVE, TOP, OPEN, NW, MX
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'windows': (8., 9.), 'cornice': (20.2, 20.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(75, 1.6, 24) + check.ring(90, 50., 12, .2) + [(x, -15., 1.6) for x in (-28., -14., 0., 14., 28., 42., 56.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone, metal = at('Glazing'), at('Glass'), at('HeroStone'), at('HeroMetal'); f = (n1 < -.9) & (y < Y0 + .8) & (x > X0); u = x - X0; tall = [m for m, k, *_ in OPEN if k in 'aAD']
    if bad == 'arches': keep &= ~(gl & f & (np.abs(u - tall[3]) < 2.5))
    if bad == 'rings': keep &= ~(stone & f & (y > Y0 + .02) & (y < Y0 + .5) & (z < F1) & (u > 30.))
    if bad == 'bay': keep &= ~(gl & (y < Y0 - .5))
    if bad == 'dome': keep &= ~(metal & (y < Y0 - .1) & (z > 3.7) & (z < 5.6) & (np.abs(u - 64.1) < 2.4))
    if bad == 'windows': keep &= ~(g & f & (z > F3) & (z < F4) & (u > 80.))
    if bad == 'balconies': keep &= ~(stone & (y < Y0 - .6) & (z > F2 - .5) & (z < F2 + 1.) & (u > 40.))
    if bad == 'teeth': keep &= ~(stone & (y < Y0 - .1) & (z > F4 - .65) & (z < F4 - .15))
    if bad == 'cornice': keep &= ~(stone & (z > EAVE) & (y < Y0 - .3))
    a = [float(size[keep & gl & f & (np.abs(u - m) < 2.2) & (z < F1)].sum()) for m in tall]; say(min(a) > 6., f'{len(a)} shop arches with glass, at least {min(a):.1f} m2 each'); r = [float(size[keep & stone & f & (y > Y0 + .02) & (y < Y0 + .5) & (np.abs(u - m) < 3.) & (z < F1)].sum()) for m in tall]; say(min(r) > 3., f'stone steps round every arch, at least {min(r):.1f} m2')
    b = float(size[keep & gl & (y < Y0 - .5)].sum()); say(b > 12., f'glass of the bay, {b:.0f} m2'); d = float(size[keep & metal & (y < Y0 - .1) & (z > 3.7) & (z < 5.6) & (np.abs(u - 64.1) < 2.4)].sum()); say(d > 10., f'tin dome of the bay, {d:.0f} m2')
    w = [len(np.unique(np.round((u[keep & g & f & (z > p) & (z < q)] - MX[0])/(MX[1] - MX[0])))) for p, q in ((F1, F2), (F2, F3), (F3, F4), (F4, EAVE))]; say(min(w) == NW, f'windows in the four upper floors: {w} ({NW} each)'); k = [int((keep & stone & (y < Y0 - .6) & (z > F2 - .5) & (z < F2 + 1.) & e).sum()) for e in (u < 40., u > 40.)]; say(min(k) > 60, f'balconies on the third row, left and right ({k[0]} and {k[1]} triangles)')
    v = float(size[keep & stone & (y < Y0 - .1) & (z > F4 - .65) & (z < F4 - .15)].sum()); say(v > 40., f'toothed ledge, {v:.0f} m2'); c = float(size[keep & stone & (z > EAVE) & (y < Y0 - .3)].sum()); say(c > 130., f'cornice, {c:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'windows' in LINES else {}, EYES, ((-36.6, -10.9, .1), (64.9, 14., 24.4)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
