"""Is ArcadeBlock.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArcadeBlock.glb [hit=<dir>/ArcadeBlockHit.glb] [measure=1] [own=1] [spoil=arches|balconies|windows|corner|panels|rail|gate|shops|roof|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import T, F0, FLOOR, FLOORS, EAVE, TOP, W, D, DEEP, SPRING, PX, PX1, PY, PIER
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'terrace': (0., 1.), 'arcade': (5.6, 6.), 'flats': (30., 31.), 'roof': (54., 54.5)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = [(-34., -23., 1.2), (-3., -27., 2.), (12., -30., 2.), (-34., -80., 24.), (48., 60., 60.), (-50., 50., 40.), (30., -24., 3.), (0., -60., 30.), (0., 60., 12.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone = at('Glazing'), at('Glass'), at('HeroStone'); lvl = lambda k: (z > F0 + FLOOR*k) & (z < F0 + FLOOR*(k + 1)); left, right = x < 0, x > 0; m = PIER/2 + 2.5
    if bad == 'arches': keep &= ~(stone & (y < -D + .3) & (y > -D - .3) & (z > SPRING) & (z < F0 - .6) & right)
    if bad == 'balconies': keep &= ~(stone & (y < -D - .5) & left & (z > 30.) & (z < 33.))
    if bad == 'windows': keep &= ~(g & (x > W - .5) & (z > 24.) & (z < 27.))
    if bad == 'corner': keep &= ~(stone & (abs(x) > W - .6) & left & (y < -D + .5) & (z > 30.))
    if bad == 'panels': keep &= ~(stone & (y > D - .1) & (n1 > .9) & left)
    if bad == 'rail': keep &= ~(stone & (y < PY + .5) & (z > T + .2) & (z < T + .8) & (x > -2.))
    if bad == 'gate': keep &= ~(at('HeroMetal') & (z < T))
    if bad == 'shops': keep &= ~(gl & (y < -D + DEEP + 1.) & right)
    if bad == 'roof': keep &= ~(at('HeroRoof') & left)
    a = [float(size[keep & stone & s & (abs(n1) > .9) & (y < -D + .1) & (y > -D - .1) & (z > SPRING) & (z < F0 - .6)].sum()) for s in (left, right)]; say(min(a) > 15., f'stone round the arches, at least {min(a):.0f} m2 in each half'); o = [float(size[keep & stone & (n1 < -.3) & (y < -D - .4) & (abs(x - q*m) < 2.7) & lvl(k)].sum()) for q in (-1, 1) for k in range(FLOORS)]; say(min(o) > 3., f'two round balconies in every floor of the front, at least {min(o):.1f} m2 each')
    w = [float(size[keep & g & s & lvl(k) & (y > -D + 3.3) & (y < D - .5)].sum()) for s in (x < -W + 2., x > W - 2.) for k in range(FLOORS)]; say(min(w) > 12., f'windows on both sides, at least {min(w):.0f} m2 a floor'); p = [float(size[keep & stone & (abs(q*x - W) < .6) & (y < -D + .5) & (z > F0)].sum()) for q in (-1, 1)]; say(min(p) > 90., f'posts and rails of the open corners, at least {min(p):.0f} m2 each')
    r = [float(size[keep & stone & (n1 > .9) & (y > D - .1) & (y < D + .3) & s & (z > F0)].sum()) for s in (left, right)]; say(min(r) > 450., f'wall of the flats at the back, at least {min(r):.0f} m2 in each half'); e = [float(size[keep & stone & (y < PY + .5) & (z > T + .2) & (z < T + .8) & k].sum()) for k in (x < -9., (x > -9.) & (x < -2.), (x > -2.) & (x < PX1))]; say(min(e) > 2.5, f'stone rail of the terrace, at least {min(e):.1f} m2 in each third')
    d = float(size[keep & at('HeroMetal') & (z < T)].sum()); say(d > 2., f'frame and awning of the garage gate, {d:.1f} m2'); v = [float(size[keep & gl & (y < -D + DEEP + 1.) & s].sum()) for s in (left, right)]; say(min(v) > 15., f'arched windows behind the arcade, at least {min(v):.0f} m2 in each half'); h = [float(size[keep & at('HeroRoof') & (n2 > .9) & s].sum()) for s in (left, right)]; say(min(h) > 360., f'flat roof, at least {min(h):.0f} m2 in each half')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof' in LINES else {}, EYES, ((-18., -18., -5.), (17., 16., 59.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
