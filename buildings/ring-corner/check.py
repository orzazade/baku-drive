"""Is RingCorner.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RingCorner.glb [hit=<dir>/RingCornerHit.glb] [measure=1] [own=1] [spoil=windows|balconies|stairs|shops|block|edge|crossing|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import E, W, N as NORTH, X, BLOCK, F0, FLOOR, LOW, HIGH, EAVE, TOP, EDGE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'floors': (12., 44.), 'block': (50., 57.)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(80, 1.6, 24) + check.ring(100, 70., 12, .2) + [(x, -14., 1.6) for x in (-30., -18., -6., 4.)] + [(x, -34., 1.6) for x in (14., 24.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone = at('Glazing'), at('Glass'), at('HeroStone'); east = (n1 < -.5) & (y < 4.) & (x < X); lvl = lambda k: (z > F0 + FLOOR*k) & (z < F0 + FLOOR*(k + 1))
    if bad == 'windows': keep &= ~(g & east & (x < -21.) & (z > 20.) & (z < 24.) & (x > -30.2))
    if bad == 'balconies': keep &= ~(stone & (y < BLOCK - .3) & (z > 30.) & (z < 36.))
    if bad == 'stairs': keep &= ~(g & (y > 3.) & (y < 4.) & (z > 30.))
    if bad == 'shops': keep &= ~(gl & (n1 > .9) & (x < 0))
    if bad == 'block': keep &= ~(stone & (n0 > .9) & (x > NORTH - .1) & (t[..., 2].max(1) > EAVE + 2.))
    if bad == 'edge': keep &= ~(stone & (z > EAVE) & (z < EAVE + EDGE) & (n1 < -.3) & (x < X))
    if bad == 'crossing': keep &= ~(g & (n0 < -.5) & (n1 < -.3) & (x < -30.) & (z > 14.) & (z < 20.))
    a = [int((keep & g & east & (x > -30.2) & (x < -21.) & lvl(k)).sum()) for k in range(LOW)]; say(min(a) >= 4, f'two windows in every floor left of the blind strip ({min(a)} triangles)'); s = [int((keep & g & (y > 3.) & (y < 4.) & (n1 < -.9) & (x > -19.) & (x < -15.) & lvl(k)).sum()) for k in range(LOW)]; say(min(s) >= 2, f'a stair window in every floor of the strip ({min(s)} triangles)')
    c = [int((keep & stone & (y < BLOCK - .3) & (x > 17.) & (x < 24.) & (z > F0 + FLOOR*k - .2) & (z < F0 + FLOOR*k + 1.1)).sum()) for k in range(HIGH)]; say(min(c) > 40, f'seventeen round balconies on the block, at least {min(c)} triangles each'); w = float(size[keep & gl & (n1 > .9)].sum()); say(w > 160., f'shop glass to the ring road, {w:.0f} m2')
    n = float(size[keep & stone & (n0 > .9) & (x > NORTH - .1) & (t[..., 2].max(1) > EAVE + 2.) & (z < TOP)].sum()); say(n > 700., f'the block is four floors higher, {n:.0f} m2 of wall in the north'); e = float(size[keep & stone & (z > EAVE) & (z < EAVE + EDGE) & (n1 < -.3) & (x < X)].sum()); say(e > 35., f'terracotta edge of the long house, {e:.0f} m2')
    q = [int((keep & g & (n0 < -.5) & (n1 < -.3) & (x < -30.) & lvl(k)).sum()) for k in range(1, LOW)]; say(min(q) >= 6, f'windows and balconies to the crossing in every floor ({min(q)} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'block' in LINES else {}, EYES, ((-46., -22.4, .1), (30.2, 21.4, 62.6)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
