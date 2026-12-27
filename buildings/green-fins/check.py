"""Is GreenFins.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GreenFins.glb [hit=<dir>/GreenFinsHit.glb] [measure=1] [own=1] [spoil=front|fins|curve|ends|back|glass|posts|roof|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F0, FLOOR, FLOORS, EAVE, TOP, UNDER, W, D, FLAT, IN, BOW, OUT
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (1., 3.5), 'middle': (20., 22.), 'roof': (38., 38.3)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = [(62., -36., 1.8), (36., -29., 1.7), (-62., -36., 1.8), (-30., -95., 14.), (0., -30., 1.7), (-60., 75., 62.), (60., 75., 62.), (0., 70., 15.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone, metal = at('Glazing'), at('Glass'), at('HeroStone'), at('HeroMetal'); lvl = lambda k: (z > F0 + FLOOR*k) & (z < F0 + FLOOR*(k + 1)); left, right = x < 0, x > 0; fr = (y < FLAT + .1) & (n1 < -.3)
    if bad == 'front': keep &= ~(g & fr & right & (z > 20.) & (z < 23.))
    if bad == 'fins': keep &= ~(metal & (y < FLAT - .1) & left & (z > 25.) & (z < 27.))
    if bad == 'curve': keep &= ~(g & (y < FLAT - OUT + .5))
    if bad == 'ends': keep &= ~(g & (x < -W + .1) & (n0 < -.9) & (y > 0.))
    if bad == 'back': keep &= ~(g & (n1 > .9) & (z > 30.) & (z < 33.))
    if bad == 'glass': keep &= ~(gl & right)
    if bad == 'posts': keep &= ~(stone & (y < IN - .5) & (z < UNDER) & (x > 10.))
    if bad == 'roof': keep &= ~(at('HeroRoof') & left)
    a = [float(size[keep & g & fr & s & lvl(k)].sum()) for s in (left, right) for k in range(FLOORS)]; say(min(a) > 80., f'green glass of the front, at least {min(a):.0f} m2 in each half of every floor'); f = [float(size[keep & metal & s & (n2 > .9) & (y < FLAT + .1) & (abs(z - F0 - FLOOR/2*k) < .08)].sum()) for s in (left, right) for k in range(1, 2*FLOORS)]; say(min(f) > 7., f'level fins on the front, at least {min(f):.1f} m2 in each half of every row')
    o = float(size[keep & g & (y < FLAT - OUT + .5)].sum()); say(o > 250., f'the middle of the curve, {o:.0f} m2 of glass'); e = [float(size[keep & g & (abs(n0) > .9) & (s*x > W - .1) & k].sum()) for s in (-1, 1) for k in (y < 0., y > 0.)]; say(min(e) > 540., f'flat glass at both ends, at least {min(e):.0f} m2 in each half'); r = [float(size[keep & g & (n1 > .9) & lvl(k)].sum()) for k in range(FLOORS)]; say(min(r) > 60., f'twelve windows in every floor at the back, at least {min(r):.0f} m2')
    v = [float(size[keep & gl & s].sum()) for s in (left, right)]; say(min(v) > 100., f'glass of the ground floor, at least {min(v):.0f} m2 in each half'); p = [float(size[keep & stone & (y < IN - .5) & (z > .0) & (z < UNDER) & (abs(x - m) < .6)].sum()) for m in np.linspace(-26., 26., 9)]; say(min(p) > 4., f'nine round posts, at least {min(p):.1f} m2 each'); h = [float(size[keep & at('HeroRoof') & (n2 > .9) & s].sum()) for s in (left, right)]; say(min(h) > 1000., f'flat roof, at least {min(h):.0f} m2 in each half')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof' in LINES else {}, EYES, ((-31., -23., -4.), (31., 23., 44.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
