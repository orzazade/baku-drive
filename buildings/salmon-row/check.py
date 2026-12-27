"""Is SalmonRow.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SalmonRow.glb [hit=<dir>/SalmonRowHit.glb] [measure=1] [own=1] [spoil=balconies|arches|glass|canopy|rail|windows|corner|lattice|back|roof|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import X0, X1, YA, YF, YB, HOUSES, SEC, FLOOR, FLOORS, F0, WX, WY, RND, G0, GFLOOR, GFLOORS, EAVE, TOP, DECK, CANOPY, ARCHES, PITCH
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'arcade': (2., 2.5), 'flats': (30.4, 31.), 'roof': (48.3, 48.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = [(14., -42., 2.2), (-60., -45., 2.2), (76., -44., 2.2), (-20., -160., 42.), (-60., 110., 75.), (90., 60., 30.), (-140., -20., 20.), (30., 80., 20.), (-30., 40., 15.), (-109., -60., 3.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone, metal = at('Glazing'), at('Glass'), at('HeroStone'), at('HeroMetal'); inn = (x > X0) & (x < X1); lvl = lambda k: (z > F0 + FLOOR*k - .2) & (z < F0 + FLOOR*k + 1.05); house_ = lambda i: (x > X0 + SEC*i) & (x < X0 + SEC*(i + 1)); bay = np.floor((x - X0)/PITCH).astype(int)
    if bad == 'balconies': keep &= ~(stone & inn & (y < YF - .5) & (y > YA) & (z > 24.) & (z < 26.) & (x > -20.))
    if bad == 'arches': keep &= ~(stone & (y < YA + .1) & (z > 2.8) & (z < 4.4) & (bay == 7))
    if bad == 'glass': keep &= ~(gl & (z > DECK) & (x < -40.))
    if bad == 'canopy': keep &= ~(at('HeroRoof') & (z < 10.) & (x < 0.) & (n2 > .5))
    if bad == 'rail': keep &= ~(metal & (y < YA + .3) & (z > DECK) & (z < DECK + 1.2) & (x > -10.))
    if bad == 'windows': keep &= ~(g & (y > YB - .5) & (y < YB + .1) & (z > 21.5) & (z < 23.8))
    if bad == 'corner': keep &= ~(g & (x > WX - RND) & (y < YA + RND) & (z > 30.) & (z < 33.))
    if bad == 'lattice': keep &= ~(at('HeroPaint') & (x > WX + .3))
    if bad == 'back': keep &= ~(stone & (y > YB + .1) & (y < YB + 1.) & inn & (x < -50.) & (z > 10.))
    if bad == 'roof': keep &= ~(at('HeroRoof') & (z > EAVE) & (x > 30.))
    o = [float(size[keep & stone & house_(i) & (y < YF - .35) & (y > YF - 1.4) & (abs(n2) < .3) & lvl(k)].sum()) for i in range(HOUSES) for k in range(1, FLOORS)]; say(min(o) > 14., f'three stacks of red balconies in each of {HOUSES} houses, at least {min(o):.0f} m2 a floor')
    a = [float(size[keep & stone & (bay == i) & (y < YA + .05) & (n1 < -.9) & (z > 2.6) & (z < 4.4)].sum()) for i in range(ARCHES)]; say(min(a) > 2., f'{ARCHES} stone arches, at least {min(a):.1f} m2 of stone round each'); v = [float(size[keep & gl & (y > YA + .5) & (n1 < -.9) & (z > DECK) & k].sum()) for k in (x < -44., (x > -44.) & (x < X1))]; say(min(v) > 180., f'glazed floor behind the rail, at least {min(v):.0f} m2 in each half')
    c0 = [float(size[keep & at('HeroRoof') & (z < 10.) & (n2 > .5) & k].sum()) for k in (x < X0/2 + X1/2 - .5, x > X0/2 + X1/2 - .5)]; say(min(c0) > 30. and sum(c0) > 350., f'red canopy, {sum(c0):.0f} m2'); r = [float(size[keep & metal & (y < YA + .3) & (z > DECK) & (z < DECK + 1.2) & house_(i)].sum()) for i in range(HOUSES)]; say(min(r) > 2., f'white rail, at least {min(r):.1f} m2 before each house')
    w = [float(size[keep & g & (n1 > .9) & inn & (y > YB - .5) & (y < YB + .1) & (z > F0 + FLOOR*k) & (z < F0 + FLOOR*(k + 1))].sum()) for k in range(FLOORS)]; say(min(w) > 45., f'windows at the back, at least {min(w):.0f} m2 a floor'); q = [float(size[keep & g & (x > WX - RND) & (y < YA + RND) & (z > G0 + GFLOOR*k) & (z < G0 + GFLOOR*(k + 1))].sum()) for k in range(GFLOORS)]; say(min(q) > 12., f'round glass corner, at least {min(q):.0f} m2 a floor')
    d = float(size[keep & at('HeroPaint') & (x > WX + .3)].sum()); say(d > 10., f'lattice rails on the wing, {d:.0f} m2'); e = [float(size[keep & stone & (y > YB + .1) & (y < YB + 1.) & k & (z > 10.)].sum()) for k in (x < -60., (x > -60.) & (x < X1 - .5))]; say(min(e) > 150., f'balconies at the back, at least {min(e):.0f} m2 in each part'); h = [float(size[keep & at('HeroRoof') & (z > EAVE) & (n2 > .9) & k].sum()) for k in (x < X1, x > X1)]; say(min(h) > 1200., f'flat roof, at least {min(h):.0f} m2 on house and wing')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof' in LINES else {}, EYES, ((-112., -29., -5.), (54., 35., 53.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
