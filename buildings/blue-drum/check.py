"""Is BlueDrum.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BlueDrum.glb [hit=<dir>/BlueDrumHit.glb] [measure=1] [own=1] [spoil=glass|bands|stairs|blind|annex|window|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import R, CY, BASE, FLOOR, FLOORS, TOP, CROWN, BAND, AF, AS, AX0, AX1, AH, AB, GAP
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'floors': (12., 40.), 'parapet': (48.7, 50.)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(75, 1.6, 24) + check.ring(90, 60., 12, .2) + [(x, -44., 1.6) for x in (-16., -5., 5., 16.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, stone, metal = at('Glazing'), at('HeroStone'), at('HeroMetal'); r = np.hypot(x, np.where(y < 0, y + CY, y - CY)); wall = n2 < .5; out = (n0*x + n1*y) > 0; street = y < AF + AS*x + .5
    if bad == 'glass': keep &= ~(g & (y < -8.) & (z > 30.) & (z < 33.))
    if bad == 'bands': keep &= ~(stone & (r > R + .1) & (z > 25.) & (z < 26.))
    if bad == 'stairs': keep &= ~(g & (np.abs(x) > 15.2) & (np.abs(y) < 8.) & (y > 0) & (x < 0))
    if bad == 'blind': keep &= ~(metal & (y > 5.) & (x > 0) & (z > 20.))
    if bad == 'annex': keep &= ~(stone & street & (z < 2.) & (x > 0))
    if bad == 'window': keep &= ~(at('Glass') & street)
    q = [float(size[keep & g & k & out & wall & (z > BASE + FLOOR*j) & (z < BASE + FLOOR*(j + 1))].sum()) for k in (y < -8., (y > 9.) & (r > R - .3)) for j in range(FLOORS)]; say(min(q) > 60., f'thirteen floors of blue glass on both round halves, at least {min(q):.0f} m2 each'); v = [float(size[keep & stone & (y < -8.) & (r > R + .1) & wall & out & (z > BASE + FLOOR*j - .1) & (z < BASE + FLOOR*j + 1.)].sum()) for j in range(FLOORS + 1)]; say(min(v) > 35., f'a double beige band round every floor, at least {min(v):.0f} m2')
    s = [int((keep & g & (np.abs(x) > 15.) & (x*k > 0) & (y > 5.) & (y < 8.6)).sum()) for k in (-1, 1)]; say(min(s) >= 13*8, f'a small window in every floor beside the dark walls ({s[0]} and {s[1]} triangles)'); d = [float(size[keep & metal & (x*k > 14.) & (y > 8.) & (y < 14.) & (r > R - .1) & wall & out & (z > 1.)].sum()) for k in (-1, 1)]; say(min(d) > 170., f'dark blind walls, at least {min(d):.0f} m2')
    a = [float(size[keep & stone & street & (n1 < -.5) & (z > -.5) & (z < AB) & k].sum()) for k in (x < 0, x > 0)]; say(min(a) > 28., f'beige plates of the annex, at least {min(a):.0f} m2 on each half'); w = float(size[keep & at('Glass') & street & (n1 < -.5)].sum()); say(w > 25., f'long window of the annex, {w:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'parapet' in LINES else {}, EYES, ((-21.5, -36.2, .1), (20., 25.5, 53.2)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
