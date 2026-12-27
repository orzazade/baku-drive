"""Is HospitalTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HospitalTower.glb [hit=<dir>/HospitalTowerHit.glb] [measure=1] [own=1] [spoil=round|strips|narrow|bands|windows|tiles|bars|porch|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import A, B, C, D, E, F as F_, PATH, LONG, END, BASE, ROW, EAVE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'halls': (1.2, 4.), 'floors': (5., 38.), 'roof edge': (39.9, 40.4)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(60, 1.6, 24) + check.ring(76, 60., 12, .2) + [(x, -20., 1.6) for x in (-14., -6., 2., 10., 18.)] + [(-21., y, 1.6) for y in (-6., 4., 12.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, metal, g = at('HeroStone'), at('HeroMetal'), at('Glazing'); street = np.array([np.interp(np.linspace(0, END, 3000), LONG, PATH[:, i]) for i in (0, 1)]).T
    U, back = np.unique(np.round(c[:, :2], 2), axis=0, return_inverse=True); j = np.array([np.argmin(np.hypot(street[:, 0] - q[0], street[:, 1] - q[1])) for q in U]); near = np.array([np.hypot(*(street[k] - q)) for k, q in zip(j, U)]); u = (j*END/2999)[back.ravel()]; d = near[back.ravel()]; on = d < .6
    if bad == 'round': keep &= ~(g & on & (u > C) & (u < D) & (z > 30.))
    if bad == 'strips': keep &= ~(g & on & (u > A) & (u < B) & (z > 20.))
    if bad == 'narrow': keep &= ~(g & on & (u > E) & (u < F_))
    if bad == 'bands': keep &= ~(stone & on & (u > F_) & (z > 25.))
    if bad == 'windows': keep &= ~(g & on & (u > F_) & (z > 30.))
    if bad == 'tiles': keep &= ~(stone & (d < .03) & (n2 < .5))
    if bad == 'bars': keep &= ~(metal & (u > C) & (u < D) & (z > BASE) & (z < EAVE - 1.))
    if bad == 'porch': keep &= ~(at('Glass') & (u > E - 1.))
    s = lambda a, c, z0, z1: float(size[keep & g & on & (n2 < .5) & (u > a) & (u < c) & (z > z0) & (z < z1)].sum()); r = [s(C, D, a, a + 9.) for a in (1., 10., 19., 28.5)]; say(min(r) > 85., f'round corner of brown glass from the foot to the top, at least {min(r):.0f} m2 in each quarter'); q = [s(A, B, a, a + 9.) for a in (1., 10., 19., 28.5)]; say(min(q) > 38., f'glass strips on the side street, at least {min(q):.0f} m2 in each quarter'); n = s(E, F_, 4., 39.); say(n > 65., f'the narrow dark strip, {n:.0f} m2')
    v = [s(F_, END, a, a + 9.) for a in (4.5, 13.5, 22.5, 31.)]; say(min(v) > 14., f'small windows on the avenue, at least {min(v):.0f} m2 in each quarter'); w = float(size[keep & stone & (d < .03) & (n2 < .5) & (z > BASE)].sum()); say(w > 1000., f'square tiles, {w:.0f} m2'); k = int((keep & metal & (u > C) & (u < D) & (z > BASE) & (z < EAVE - 1.)).sum()); say(k > 3000, f'bars on the round corner ({k} triangles)')
    p = float(size[keep & at('Glass') & (u > E - 1.) & (n1 < -.5)].sum()); say(p > 10., f'glass doors in the porch, {p:.0f} m2')
    m = keep & stone & (d < .03) & (n1 < -.9) & (u > F_ + 1); f = [float(size[m & (z > BASE + ROW*a) & (z < BASE + ROW*(a + 2))].sum()) for a in (29, 37)]; say(min(f) > 20., f'tiles of the brown bands, at least {min(f):.0f} m2 each')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-18.8, -17.3, .1), (16.8, 14.3, 43.4)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
