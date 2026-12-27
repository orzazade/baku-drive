"""Is IbrahimMosque.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/IbrahimMosque.glb [hit=<dir>/IbrahimMosqueHit.glb] [measure=1] [own=1] [spoil=lattice|door|panel|spouts|pilasters|steps|arches|glass|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import W, D, WW, W0, W1, WINS, DOOR, PIL
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'wall': (.7, 4.), 'roof edge': (4.6, 4.85)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(24, 1.6, 24) + check.ring(30, 14., 12, .2) + [(x, -7., 1.6) for x in (-5., -2.5, 0., 2.5, 5.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, wood = at('HeroStone'), at('HeroWood'); f = n1 < -.9; u = x + W; m, w, z0, z1, z2 = DOOR
    if bad == 'lattice': keep &= ~(at('HeroPaint') & (np.abs(u - WINS[0]) < WW/2) & (z > W0) & (z < W1) & (y > -D + .1) & (y < -D + .3))
    if bad == 'door': keep &= ~wood
    if bad == 'panel': keep &= ~(stone & (np.abs(u - 9.08) < .5) & (z > 2.72) & (z < 3.5) & (y < -D + .12) & (y > -D + .03))
    if bad == 'spouts': keep &= ~(stone & (t[..., 1].min(1) < -D - .4) & (z > 4.))
    if bad == 'pilasters': keep &= ~(stone & (y < -D - .03) & (z < 2.4) & (z > .4) & (np.abs(u - 3.66) < .3))
    if bad == 'steps': keep &= ~(at('HeroStep'))
    if bad == 'arches': keep &= ~(stone & (z > W1 + .02) & (z < 3.12) & (y < -D - .085))
    if bad == 'glass': keep &= ~at('Glass')
    a = [float(size[keep & at('HeroPaint') & f & (np.abs(u - q) < WW/2) & (z > W0) & (z < W1) & (y > -D + .1) & (y < -D + .3)].sum()) for q in WINS]; say(min(a) > .4 and max(a) < 1.1, f'stone lattice in both windows, {a[0]:.2f} and {a[1]:.2f} m2 of {WW*(W1 - W0):.2f}'); q = float(size[keep & wood & f].sum()); say(.5 < q < 1.3, f'wooden lattice door, {q:.2f} m2')
    p = int((keep & stone & (np.abs(u - 9.08) < .5) & (z > 2.72) & (z < 3.5) & (y < -D + .12) & (y > -D + .03)).sum()); say(p > 400, f'carved panel over the door ({p} triangles)'); r = [float(-P[F[keep & stone & (np.abs(u - k) < .3) & (z > 4.3) & (z < 4.7)]][..., 1].min() - D) for k in (3.71, 7.12)]; say(min(r) > .95, f'two water spouts, {min(r):.2f} m out')
    l = [float(size[keep & stone & f & (y < -D - .03) & (z < 2.4) & (z > .4) & (u > b0) & (u < b1)].sum()) for b0, b1 in PIL]; say(min(l) > .7, f'four flat pilasters, at least {min(l):.2f} m2'); s = len(set(np.round(z[keep & at('HeroStep') & (n2 > .9)], 2))); say(s == 3, f'{s} levels of steps'); o = int((keep & stone & (z > W1 + .02) & (z < 3.12) & (y < -D - .085) & (np.abs(u - WINS[0]) < .5)).sum()); say(o > 20, f'ogee arch over the window ({o} triangles)'); g = float(size[keep & at('Glass') & f].sum()); say(g > 3., f'dark hall behind the lattices, {g:.1f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-5.7, -3.6, .1), (5.7, 2.6, 4.9)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
