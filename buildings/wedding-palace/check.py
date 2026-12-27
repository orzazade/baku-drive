"""Is WeddingPalace.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WeddingPalace.glb [hit=<dir>/WeddingPalaceHit.glb] [measure=1] [own=1] [spoil=arches|row|gable|letters|corner|steps|door|side|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import W, D, F1, F2, F3, EAVE, GABLE, ARCH, ROW
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'ground floor': (.7, 3.3), 'second floor': (4.2, 6.7), 'upper floors': (7.8, 14.), 'roof edge': (14.2, 14.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(50, 1.6, 24) + check.ring(60, 30., 12, .2) + [(x, -22., 1.6) for x in (-12., -6., 0., 6., 12.)] + [(-18., y, 1.6) for y in (-8., 6.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, paint, g = at('HeroStone'), at('HeroPaint'), at('Glazing'); f = n1 < -.9; blue = paint & (z > GABLE + .4) & (y < -D + 1.0) & f
    if bad == 'arches': keep &= ~(g & f & (z > F3) & (np.abs(x + W - ARCH[2]) < 1.))
    if bad == 'row': keep &= ~(g & f & (y < -D + .5) & (z > F2) & (z < F3))
    if bad == 'gable': keep &= ~(stone & (t[..., 2].max(1) > EAVE + .5))
    if bad == 'letters': keep &= ~(blue & (x > 2.))
    if bad == 'corner': keep &= ~(paint & (x < -W - .02))
    if bad == 'steps': keep &= ~(stone & (n2 < -.9) & (np.abs(z - F2 + .25) < .05))
    if bad == 'door': keep &= ~at('Glass')
    if bad == 'side': keep &= ~(g & (n0 < -.9) & (z > F2))
    a = [float(size[keep & g & f & (y < -D + .5) & (z > F3) & (np.abs(x + W - m) < .8)].sum()) for m in ARCH]; say(min(a) > 1.8, f'five round topped windows, at least {min(a):.1f} m2'); r = [float(size[keep & g & f & (y < -D + .5) & (z > F2) & (z < F3) & (np.abs(x + W - m) < .5)].sum()) for m in ROW]; say(len(r) == 13 and min(r) > 1., f'{len(r)} narrow windows in a row, at least {min(r):.1f} m2')
    h = float(P[F[keep & stone & (np.abs(x) < 3.) & (y < -D + .6)]][..., 2].max()); say(h > EAVE + .9, f'the low gable, {h:.1f} m'); q = [int((keep & blue & (x*k > 2.) & (np.abs(x) < 11.)).sum()) for k in (-1, 1)]; say(min(q) > 100, f'roof letters left and right ({q} triangles)'); e = int((keep & blue & (np.abs(x) < 2.5) & (np.ptp(t[..., 0], axis=1) < 1.) & (np.ptp(t[..., 2], axis=1) > .3) & (size > .02)).sum()); say(e < 12, f'no letters in the gap ({e} triangles)')
    k = int((keep & paint & (x < -W - .02)).sum()); say(k > 300, f'the word down the corner ({k} triangles)'); s = [float(y[g & f & (y < -D + 3.) & (z > u) & (z < v)].mean()) for u, v in ((.5, 3.2), (F1, F2), (F2, F3))]; say(s[0] > s[1] + .3 > s[2] + .6, f'the floors step out: windows at {s[0]:.2f}, {s[1]:.2f}, {s[2]:.2f}'); u = float(size[keep & stone & (n2 < -.9) & (np.abs(z - F2 + .25) < .05)].sum()); say(u > 14., f'closed from below, {u:.0f} m2')
    d = float(size[keep & at('Glass') & f].sum()); say(d > 6., f'glass door, {d:.1f} m2'); w = float(size[keep & g & (n0 < -.9) & (z > F2)].sum()); say(w > 50., f'windows of the pale side, {w:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-12.7, -15.6, .1), (12.4, 15.8, 18.2)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
