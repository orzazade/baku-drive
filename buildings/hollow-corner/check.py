"""Is HollowCorner.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HollowCorner.glb [hit=<dir>/HollowCornerHit.glb] [measure=1] [own=1] [spoil=arches|porch|gallery|balconies|windows|word|shops|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, LOW, LEDGE, F as ROWS, A, C, OUT, DIR, LEN, X1
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-2.9, -.5), 'halls': (1., 3.9), 'flats': (9., 13.8), 'high edge': (21.7, 21.95)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(52, 1.6, 24) + check.ring(85, 45., 12, .2) + [(-38., -4., 1.6), (-34., -9., 1.6), (-10., -15., 1.6), (8., -15., 1.6), (26., -15., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    d = (x - A[0])*OUT[0] + (y - A[1])*OUT[1]; u = (x - A[0])*DIR[0] + (y - A[1])*DIR[1]; head = (u > .1) & (u < LEN - .1) & (d > -4.6); street = (y < -8.) & (x > -25.5)
    if bad == 'arches': keep &= ~(head & (z > ROWS[2] + 1.45) & (z < ROWS[2] + 2.75) & (np.abs(n2) > .1) & (np.abs(n2) < .98))
    if bad == 'porch': keep &= ~(head & (d > -1.1) & (z < 7.) & (z > .1) & at('HeroStone'))
    if bad == 'gallery': keep &= ~(head & (z > ROWS[3] + .7) & (z < ROWS[3] + 2.4))
    if bad == 'balconies': keep &= ~((y < -9.4) & (z > ROWS[1]) & (z < ROWS[2]))
    if bad == 'windows': keep &= ~(at('Glazing') & street & (z > ROWS[1]) & (z < ROWS[2]))
    if bad == 'word': keep &= ~at('Lamp')
    if bad == 'shops': keep &= ~at('Glass')
    a = float(size[keep & head & at('HeroStone') & (z > ROWS[2] + 1.45) & (z < ROWS[2] + 2.75) & (np.abs(n2) > .1) & (np.abs(n2) < .98)].sum()); say(a > 5., f'three pointed arches, {a:.1f} m2 of slanting stone')
    p = float(size[keep & head & (d > -1.1) & (z < 7.) & (z > .1) & at('HeroStone')].sum()); say(p > 60., f'the porch stands out before the hollow front, {p:.0f} m2'); g = float(size[keep & head & (z > ROWS[3] + .7) & (z < ROWS[3] + 2.4) & (d < -1.6)].sum()); say(g > 15., f'the gallery under the roof is open, {g:.0f} m2')
    top = ROWS + [LOW]; b = [int((keep & (y < -9.4) & (z > top[k]) & (z < top[k + 1])).sum()) for k in range(3)]; say(min(b) > 700, f'balconies on three floors of the long side, {min(b)} triangles or more')
    w = [int((keep & at('Glazing') & street & (z > top[k]) & (z < top[k + 1])).sum()) for k in range(3)]; say(min(w) >= 34, f'windows on three floors of the long side, at least {min(w)//2}'); say((keep & at('Lamp')).sum() > 40, 'the lit word stands over the door'); s = float(size[keep & at('Glass') & street & (n1 < -.9)].sum()); say(s > 65., f'shop glass on the long side, {s:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-31.9, -8.58, .1), (30.7, 18.45, 18.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
