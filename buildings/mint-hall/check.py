"""Is MintHall.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MintHall.glb [hit=<dir>/MintHallHit.glb] [measure=1] [own=1] [spoil=left|right|belt|mint|shaft|wing|windows|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, WINGTOP, SHAFT, CAP, G0, FLOOR, FLOORS, BELT, PLINTH
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'mint': (1.2, 3.), 'floors': (7., 18.), 'shaft': (21.5, 22.3)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(60, 1.6, 24) + check.ring(75, 50., 12, .2) + [(x, -24., 1.6) for x in (-20., -10., 0., 10., 20.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, metal = at('Glazing'), at('Glass'), at('HeroMetal'); f = (n1 < -.3) & (y < -3.)
    if bad == 'left': keep &= ~(g & f & (x < -4.) & (z > 12.) & (z < 16.))
    if bad == 'right': keep &= ~(g & f & (x > 4.) & (z > 16.))
    if bad == 'belt': keep &= ~(metal & (z > BELT - .1) & (z < G0) & (x < -4.))
    if bad == 'mint': keep &= ~(gl & f & (x > 4.) & (z < BELT + .1))
    if bad == 'shaft': keep &= ~(gl & (np.abs(x) < 3.9) & (z > 14.))
    if bad == 'wing': keep &= ~(g & (x > 22.2) & f)
    if bad == 'windows': keep &= ~(g & (n1 > .9) & (y > 20.) & (z > 10.))
    q = [float(size[keep & g & f & k & (z > G0 + FLOOR*j) & (z < G0 + FLOOR*(j + 1))].sum()) for k in ((x < -3.5), (x > 3.5) & (x < 21.8)) for j in range(FLOORS)]; say(min(q) > 55., f'four floors of grey blue glass left and right of the shaft, at least {min(q):.0f} m2 each'); w = float(size[keep & g & f & (x > 22.2) & (z > G0)].sum()); say(w > 25., f'lower piece on the right, {w:.0f} m2')
    b = [float(size[keep & metal & k & (z > BELT - .1) & (z < G0) & (n1 < -.3)].sum()) for k in (x < -4., x > 4.)]; say(min(b) > 14., f'black belt, at least {min(b):.0f} m2 on each side'); m = [float(size[keep & gl & f & k & (z < BELT + .1)].sum()) for k in (x < -4., (x > 4.) & (x < 20.))]; say(min(m) > 65., f'mint glass of the foot, at least {min(m):.0f} m2 on each side')
    s = float(size[keep & gl & (np.abs(x) < 3.9) & (z > 3.8)].sum()); say(s > 170., f'green glass of the stair shaft, {s:.0f} m2'); r = [int((keep & g & (n1 > .9) & (y > 20.) & (z > a) & (z < a + FLOOR)).sum()) for a in (G0, G0 + FLOOR, G0 + 2*FLOOR)]; say(min(r) >= 18, f'nine windows in every floor at the back ({min(r)} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'shaft' in LINES else {}, EYES, ((-24.6, -17.2, .1), (26.6, 29.6, 24.3)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
