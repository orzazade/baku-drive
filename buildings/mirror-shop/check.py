"""Is MirrorShop.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MirrorShop.glb [hit=<dir>/MirrorShopHit.glb] [measure=1] [own=1] [spoil=blue|bars|columns|shops|tiles|stripes|stairs|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import W, D, R, LOW, G0, G1, TILE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'terrace': (.4, 1.), 'shops': (1.5, 4.5), 'floors': (5.6, 13.), 'roof edge': (13.4, 14.0)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(40, 1.6, 24) + check.ring(50, 26., 12, .2) + [(x, -10., 1.6) for x in (-10., -5., 0., 5., 10.)] + [(-12.5, y, 1.6) for y in (-3., 3.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, metal = at('HeroStone'), at('HeroMetal'); front, left = n1 < -.9, n0 < -.9; k = R - .06; C = ((-W + k, -D + k), (W - k, -D + k), (-W + k, D - k))
    if bad == 'blue': keep &= ~(at('Glazing') & left & (x < -W))
    if bad == 'bars': keep &= ~(metal & (y < -D - .02) & (z > G0) & (z < G1))
    if bad == 'columns': keep &= ~(metal & (np.hypot(x - C[2][0], y - C[2][1]) < R + .1) & (z > LOW + .3) & (z < TILE - .2))
    if bad == 'shops': keep &= ~(at('Glass') & front)
    if bad == 'tiles': keep &= ~(stone & (y < -D - .01) & (z > LOW))
    if bad == 'stripes': keep &= ~(at('HeroPaint') & (z > 8.6) & (z < 9.15))
    if bad == 'stairs': keep &= ~(at('HeroStep') & (y < -D - .1) & (n2 > .9))
    g = [float(size[keep & at('Glazing') & w].sum()) for w in (front & (y < -D), left & (x < -W))]; say(g[0] > 70. and g[1] > 33., f'blue mirror glass on both street sides, {g[0]:.0f} and {g[1]:.0f} m2'); m = int((keep & metal & (y < -D - .02) & (z > G0) & (z < G1) & (np.abs(x) < W - 2.)).sum()); say(m > 50, f'pale bars between the panes ({m} triangles)')
    q = [int((keep & metal & (np.hypot(x - a, y - c) < R + .1) & (z > LOW + .3) & (z < TILE - .2)).sum()) for a, c in C]; say(min(q) > 100, f'three fluted corner columns, at least {min(q)} triangles'); s = [float(size[keep & at('Glass') & w].sum()) for w in (front, left)]; say(s[0] > 40. and s[1] > 25., f'dark shop glass under the box, {s[0]:.0f} and {s[1]:.0f} m2'); o = float(y[at('Glass') & front].min()) + D; say(o > 1.2, f'it stands back by {o:.2f} m')
    v = float(size[keep & stone & front & (y < -D - .01) & (z > LOW)].sum()); say(v > 30., f'white tiles of the front, {v:.0f} m2'); p = int((keep & at('HeroPaint') & (z > 8.6) & (z < 9.15) & (y < -D)).sum()); say(p >= 40, f'blue stripes between the windows ({p} triangles)'); e = len(set(np.round(z[keep & at('HeroStep') & (y < -D - .1) & (n2 > .9)], 2))); say(e >= 7, f'{e} steps at the front')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-10.6, -7.5, .1), (9.2, 6., 15.4)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
