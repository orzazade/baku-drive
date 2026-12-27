"""Is WhiteRibs.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WhiteRibs.glb [hit=<dir>/WhiteRibsHit.glb] [measure=1] [own=1] [spoil=ribs|grooves|loggias|rails|corners|shops|back|sides|roof|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F0, FLOOR, FLOORS, EAVE, TOP, W, D, END, PLAIN, OPEN, RIB, STACKS, OUT
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (1., 3.), 'flats': (15., 16.), 'roof': (30.2, 30.4)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = [(34., -38., 1.8), (8., -26., 1.7), (-34., -38., 1.8), (-22., -62., 12.), (-45., 48., 42.), (45., 48., 42.), (0., 40., 8.), (50., 0., 8.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone = at('Glazing'), at('Glass'), at('HeroStone'); lvl = lambda k: (z > F0 + FLOOR*k) & (z < F0 + FLOOR*(k + 1)); left, right = x < 0, x > 0; x0 = -W + END + PLAIN; step = OPEN + RIB
    if bad == 'ribs': keep &= ~(stone & (y < -D - .1) & (n1 < -.9) & (z > F0) & (x > 2.) & (x < 5.))
    if bad == 'grooves': keep &= ~(stone & (y < -D - .25) & (y > -D - OUT + .02) & (n1 < -.9) & (z > F0) & right)
    if bad == 'loggias': keep &= ~(g & (y > -D + 1.) & (y < -D + 2.) & (z > 14.) & (z < 17.))
    if bad == 'rails': keep &= ~(at('HeroPaint') & (abs(y + D) < .16) & left & (z > 10.))
    if bad == 'corners': keep &= ~(g & (y < -D + .3) & (x > W - END))
    if bad == 'shops': keep &= ~(gl & (y < -D + 1.) & left)
    if bad == 'back': keep &= ~(g & (y > D - 2.) & (z > 20.) & (z < 23.))
    if bad == 'sides': keep &= ~(g & (x > W - .3))
    if bad == 'roof': keep &= ~(at('HeroRoof') & right)
    a = [float(size[keep & stone & (n1 < -.9) & (y < -D - .1) & (z > F0) & (x > x0 + OPEN + step*i) & (x < x0 + step*(i + 1))].sum()) for i in range(STACKS - 1)]; say(min(a) > 42., f'six wide ribs, at least {min(a):.0f} m2 each'); v = [float(size[keep & stone & (n1 < -.9) & (y < -D - .25) & (y > -D - OUT + .02) & (z > F0) & s].sum()) for s in (left, right)]; say(min(v) > 35., f'brown grooves in the ribs, at least {min(v):.0f} m2 in each half')
    o = [float(size[keep & g & (y > -D + 1.) & (y < -D + 2.) & (x > x0 + step*i) & (x < x0 + step*i + OPEN) & lvl(k)].sum()) for i in range(STACKS) for k in range(FLOORS)]; say(min(o) > 2., f'door and window in all {STACKS*FLOORS} loggias of the front, at least {min(o):.1f} m2 each'); r = [float(size[keep & at('HeroPaint') & (abs(y + D) < .16) & (abs(x) < W - END) & s & (z > F0)].sum()) for s in (left, right)]; say(min(r) > 60., f'dark rails, at least {min(r):.0f} m2 in each half')
    e = [float(size[keep & g & (y < -D + .3) & (s*x > W - END)].sum()) for s in (-1, 1)]; say(min(e) > 14., f'row of windows at both front corners, at least {min(e):.0f} m2'); w = [float(size[keep & gl & (y < -D + 1.) & s].sum()) for s in (left, right)]; say(min(w) > 45., f'glass of the shops, at least {min(w):.0f} m2 in each half')
    q = [float(size[keep & g & (y > D - 2.) & lvl(k)].sum()) for k in range(FLOORS)]; say(min(q) > 18., f'windows at the back, at least {min(q):.0f} m2 a floor'); d = [float(size[keep & g & (s*x > W - .3)].sum()) for s in (-1, 1)]; say(min(d) > 75., f'windows on the short sides, at least {min(d):.0f} m2 each'); h = [float(size[keep & at('HeroRoof') & (n2 > .9) & s].sum()) for s in (left, right)]; say(min(h) > 300., f'flat roof, at least {min(h):.0f} m2 in each half')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof' in LINES else {}, EYES, ((-18., -13., -5.), (18., 14., 36.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
