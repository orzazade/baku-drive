"""Is TealTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TealTower.glb [hit=<dir>/TealTowerHit.glb] [measure=1] [own=1] [spoil=teal|windows|hall|columns|entrance|blades|roofglass|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, HALL, HIGH, N as FLOORS, Z as FLOOR, XE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'floors': (12., 36.), 'roof edge': (38.1, 38.9)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(56, 1.6, 24) + check.ring(95, 58., 12, .2) + [(x, -20., 1.6) for x in (-9., 0., 9.)] + [(9., -14., 1.6), (27., -16., 1.6), (29., 0., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    curve = (x > 2.7) & (x < 15.8) & (y < -7.8); west = (x > -16.4) & (x < -7.3) & (y > -5.95) & (y < -5.5); Q = [(3.9, 6.9), (8.2, 11.2), (12.6, 15.6)]
    if bad == 'teal': keep &= ~(at('Glazing') & curve & (z > 20.) & (z < 24.))
    if bad == 'windows': keep &= ~(at('Glazing') & west & (z > 17.) & (z < 21.))
    if bad == 'hall': keep &= ~(at('Glass') & (x > 2.7) & (y < 6.))
    if bad == 'columns': keep &= ~(at('HeroStone') & (x > 7.) & (x < 12.) & (y < -7.) & (z < 7.2))
    if bad == 'entrance': keep &= ~(at('HeroMetal') & (np.abs(x + 3.7) < 2.6) & (z < 4.1) & (y < -8.))
    if bad == 'blades': keep &= ~(at('HeroMetal') & (x > XE + .01) & (z > 15.) & (z < 25.))
    if bad == 'roofglass': keep &= ~(at('Glazing') & (z > EAVE))
    g = [float(size[keep & at('Glazing') & curve & (n1 < -.5) & (z > f) & (z < f + HIGH)].sum()) for f in FLOOR]; say(len(g) == FLOORS and min(g) > 40., f'curved glass on each of {FLOORS} floors, at least {min(g):.0f} m2')
    w = [int((keep & at('Glazing') & west & (z > f + 1.) & (z < f + 2.1)).sum()) for f in [HALL - HIGH] + list(FLOOR)]; say(min(w) > 3, f'one wide window on each floor of the west part, at least {min(w)} triangles')
    a = float(size[keep & at('Glass') & (x > 2.7) & (y < 6.) & (n2*n2 < .1) & (z < HALL)].sum()); say(a > 90., f'glass of the hall, {a:.0f} m2')
    q = [int((keep & at('HeroStone') & (x > u) & (x < v) & (y < -7.) & (z < 7.2) & (z > .1)).sum()) for u, v in Q]; say(min(q) > 40, f'round columns before the hall, at least {min(q)} triangles each')
    e = int((keep & at('HeroMetal') & (np.abs(x + 3.7) < 2.6) & (z < 4.1) & (y < -8.)).sum()); say(e > 150, f'the golden entrance ({e} triangles)')
    r = [int((keep & at('HeroMetal') & (x > XE + .01) & (z > f) & (z < f + HIGH)).sum()) for f in FLOOR]; say(min(r) > 30, f'sun blades on the east side on each floor, at least {min(r)} triangles')
    k = float(size[keep & at('Glazing') & (z > EAVE)].sum()); say(k > 60., f'wall of glass on the roof edge, {k:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-21.5, -11.6, .1), (22.4, 6.4, 42.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
