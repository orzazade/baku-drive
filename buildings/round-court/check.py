"""Is RoundCourt.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RoundCourt.glb [hit=<dir>/RoundCourtHit.glb] [measure=1] [own=1] [spoil=arches|shops|bands|windows|loggias|ledge|court|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import WAY, F0, FLOOR, FLOORS, EAVE, TOP, LEDGE, IN, PAR, B, C, A
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'podium': (5., 7.), 'floors': (12., 46.)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(85, 1.6, 24) + check.ring(105, 70., 12, .2) + [(x, -38., 1.6) for x in (-30., -18., -6., 6., 18., 30.)] + [(x, 2., 1.6) for x in (-30., -10., 8.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone = at('Glazing'), at('Glass'), at('HeroStone'); f = (n1 < -.9) & (y < A[1] + 1.8) & (x > A[0]) & (x < B[0]); lvl = lambda k: (z > F0 + FLOOR*k) & (z < F0 + FLOOR*(k + 1)); e = np.array(C) - np.array(B); w = e/np.linalg.norm(e); ne = ((x - B[0])*w[1] - (y - B[1])*w[0] > -1.6) & (x > B[0]) & (y < C[1]); sw = (x < A[0]) & (y < -24.)
    if bad == 'arches': keep &= ~(g & f & (z < LEDGE) & (x > 10.))
    if bad == 'shops': keep &= ~(gl & f & (x < 0))
    if bad == 'bands': keep &= ~(stone & ne & (z > 20.) & (z < 24.))
    if bad == 'windows': keep &= ~(g & f & (z > 30.) & (z < 33.))
    if bad == 'loggias': keep &= ~(g & (y > A[1] + 1.2) & (y < A[1] + 1.6) & (z > 40.))
    if bad == 'ledge': keep &= ~(stone & (z > LEDGE) & (z < LEDGE + 1.1) & (y < A[1] + .9))
    if bad == 'court': keep &= ~(g & (n1 < -.9) & (y > 5.) & (z > 30.))
    a = [float(size[keep & g & f & (z > 4.7) & (z < LEDGE) & k].sum()) for k in (x < -13., (x > -13.) & (x < 7.), x > 7.)]; say(min(a) > 16., f'round arches over the shops, at least {min(a):.0f} m2 in each third'); s = [float(size[keep & gl & f & k].sum()) for k in (x < 0, x > 0)]; say(min(s) > 40., f'shop glass, at least {min(s):.0f} m2 in each half')
    b = [float(size[keep & stone & k & (n2 < .3) & (z > F0 + FLOOR*j - .4) & (z < F0 + FLOOR*j + PAR)].sum()) for k in (ne, sw) for j in range(FLOORS)]; say(min(b) > 14., f'a solid round band on every floor of both corners to the avenue, at least {min(b):.0f} m2'); v = [int((keep & g & f & lvl(k)).sum()) for k in range(FLOORS)]; say(min(v) >= 60, f'windows to the avenue on twelve floors, at least {min(v)} triangles each')
    l = [float(size[keep & g & (n1 < -.9) & (y > A[1] + 1.2) & (y < A[1] + 1.6) & (x > A[0]) & (x < B[0]) & lvl(k)].sum()) for k in range(FLOORS)]; say(min(l) > 15., f'glass in the open loggias, at least {min(l):.0f} m2 a floor'); c = float(size[keep & stone & (z > LEDGE) & (z < LEDGE + 1.1) & (y < A[1] + .9)].sum()); say(c > 90., f'heavy ledge under the flats, {c:.0f} m2'); q = [int((keep & g & (n1 < -.9) & (y > 5.) & lvl(k)).sum()) for k in range(FLOORS)]; say(min(q) >= 30, f'windows to the court, at least {min(q)} triangles a floor')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'floors' in LINES else {}, EYES, ((-41.5, -33.4, .1), (42.5, 39.8, 51.6)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
