"""Is DomeTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/DomeTower.glb [hit=<dir>/DomeTowerHit.glb] [measure=1] [own=1] [spoil=round|dome|bricks|balconies|arches|row|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, HIGH, BASE, Z as Z0, STRIPS, R, CX, CY
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'floors': (12., 34.), 'roof edge': (36.3, 36.4)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(56, 1.6, 24) + check.ring(90, 58., 12, .2) + [(x, -26., 1.6) for x in (-16., 0., 12.)] + [(24., y, 1.6) for y in (-18., 0., 14.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone = at('HeroStone'); rr = np.hypot(x - CX, y - CY)
    AX = [16.4 - 7.0 - m for k, m in STRIPS if k == 'A']; BY = [-11.1 + m for k, m in STRIPS if k == 'B']; BX = [16.4 - 7.0 - m for k, m in STRIPS if k == 'B']; f1, f2 = y < -17.9, x > 16.2
    if bad == 'round': keep &= ~(at('Glazing') & (rr > R - .3) & (rr < R + .1) & (z > 20.) & (z < 22.4))
    if bad == 'dome': keep &= ~(at('HeroRoof') & (z > EAVE + 2.) & (rr < R + .3))
    if bad == 'bricks': keep &= ~(stone & f1 & (np.abs(x - AX[0]) < 1.3) & (y < -18.14) & (y > -18.16))
    if bad == 'balconies': keep &= ~(stone & f2 & (np.abs(y - BY[0]) < 1.8) & (x > 16.7) & (z > 20.) & (z < 24.))
    if bad == 'arches': keep &= ~(at('Glass') & (y < -17.) & (x < -8.))
    if bad == 'row': keep &= ~(stone & (y < -18.8) & (z > BASE) & (z < BASE + 1.2) & (x < 8.))
    a = [float(size[keep & at('Glazing') & (rr > R - .3) & (rr < R + .1) & (z > f) & (z < f + HIGH)].sum()) for f in Z0]; say(min(a) > 12., f'broad windows in the round corner on each floor, at least {min(a):.0f} m2'); d = float(size[keep & at('HeroRoof') & (z > EAVE + 2.) & (rr < R + .3)].sum()); say(d > 50., f'the red dome, {d:.0f} m2')
    q = [float(size[keep & stone & f1 & (np.abs(x - v) < 1.3) & (y < -18.14) & (y > -18.16) & (n1 < -.9)].sum()) for v in AX]; say(min(q) > 8., f'panels of brick between the broad windows, {min(q):.1f} m2 or more')
    c = [int((keep & stone & f1 & (np.abs(x - v) < 1.8) & (y < -18.4) & (z > f - .3) & (z < f + 1.1)).sum()) for v in BX for f in Z0[1:]] + [int((keep & stone & f2 & (np.abs(y - v) < 1.8) & (x > 16.7) & (z > f - .3) & (z < f + 1.1)).sum()) for v in BY for f in Z0[1:]]; say(min(c) > 60, f'deep balconies on both fronts, at least {min(c)} triangles each')
    MX = [16.4 - 7.0 - v for v in (2.9, 7.9, 12.9, 17.9, 22.9, 27.9)]; g = [float(size[keep & at('Glass') & (y < -17.) & (np.abs(x - v) < 2.) & (n1 < -.9)].sum()) for v in MX]; say(min(g) > 15., f'glass in six arches on Nizami street, at least {min(g):.0f} m2'); w = int((keep & stone & (y < -18.8) & (z > BASE) & (z < BASE + 1.2) & (x < 8.)).sum()); say(w > 5000, f'the row of balconies over the arches ({w} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-22.4, -19.9, .1), (18.2, 20.6, 43.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
