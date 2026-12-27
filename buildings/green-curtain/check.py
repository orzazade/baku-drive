"""Is GreenCurtain.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GreenCurtain.glb [hit=<dir>/GreenCurtainHit.glb] [measure=1] [own=1] [spoil=curtain|crown|bay|strips|point|doors|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import W, D, G0, G1, ROW, C1, C2, C3, TOP, POINT, XL, XR, BAND, BAYTOP
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'floors': (14., 38.), 'crown': (44., 45.5)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(70, 1.6, 24) + check.ring(90, 60., 12, .2) + [(x, -20., 1.6) for x in (-14., -7., 0., 7., 14.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, stone, metal = at('Glazing'), at('HeroStone'), at('HeroMetal'); f = n1 < -.5
    if bad == 'curtain': keep &= ~(g & f & (z > 25.) & (z < 29.) & (y < -D + .1))
    if bad == 'crown': keep &= ~(stone & (z > C3) & (z < TOP + .1) & (x > W + .1))
    if bad == 'bay': keep &= ~(g & (x < -W - .5) & (z < BAYTOP))
    if bad == 'strips': keep &= ~(g & (n0 > .9) & (z > 20.) & (z < 24.))
    if bad == 'point': keep &= ~(g & (z > TOP + 2.) & (n0 > .3))
    if bad == 'doors': keep &= ~(at('Glass') & (x > -W))
    q = [float(size[keep & g & f & (y < -D + .1) & (x > XL) & (x < XR) & (z > G0 + ROW*k) & (z < G0 + ROW*(k + 1))].sum()) for k in range(20)]; say(min(q) > 20., f'twenty rows of glass in the curtain, at least {min(q):.0f} m2 each'); c1 = [float(size[keep & stone & k & (z > C3) & (z < TOP + .1)].sum()) for k in ((n1 < -.5) & (y < -D), (n0 > .9) & (x > W), (n1 > .9) & (y > D), (n0 < -.9) & (x < -W))]; say(min(c1) > 50., f'stone crown on all four sides, at least {min(c1):.0f} m2')
    b = float(size[keep & g & (x < -W) & (z < BAYTOP) & (n2 < .5)].sum()); say(b > 30., f'round glass bay, {b:.0f} m2'); r = [float(size[keep & g & (n0*k > .9) & (z > G0 + ROW*j) & (z < G0 + ROW*(j + 2)) & (np.abs(x) > W - 1.1)].sum()) for k in (-1, 1) for j in range(0, 20, 2)]; say(min(r) > 10., f'five strips of glass on each side, at least {min(r):.1f} m2 a floor')
    p = [float(size[keep & g & (z > TOP + 1.7) & (k > .3)].sum()) for k in (n0, -n0, n1, -n1)]; say(min(p) > 30., f'roof point of green glass, at least {min(p):.0f} m2 to each side'); v = float(size[keep & at('Glass') & f & (x > -W)].sum()); say(v > 40., f'glass of the entrance hall, {v:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'crown' in LINES else {}, EYES, ((-16.2, -13.2, .1), (12.2, 11.2, 57.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
