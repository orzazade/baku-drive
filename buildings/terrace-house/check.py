"""Is TerraceHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TerraceHouse.glb [hit=<dir>/TerraceHouseHit.glb] [measure=1] [own=1] [spoil=windows|corner|tin|brackets|iron|blocks|wall|stairs|eave|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F1, F2, F3, F4, F5, FLOOR, WALL, EAVE, W, D, FRONT, SIDE, BIG, DEEP, TX, TY, TOP
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'terrace': (.7, 4.), 'floors': (6., 22.), 'roof edge': (22.8, 23.1)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(44, 1.6, 24) + check.ring(60, 40., 12, .2) + [(-10., -18., 1.6), (0., -18., 1.6), (-20., 0., 1.6), (-20., 6., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, paint = at('HeroStone'), at('HeroPaint'); XF, YS = [-W + v for v in FRONT], [-D + v for v in SIDE]
    if bad == 'windows': keep &= ~(at('Glazing') & (y < -D + .5) & (z > F5) & (x > 0))
    if bad == 'corner': keep &= ~(stone & (t[:, :, 0].min(1) < -W - 1.) & (t[:, :, 1].min(1) < -D - 1.) & (z > F3 - .5) & (z < F3 + .1))
    if bad == 'tin': keep &= ~(paint & (z > F3 + 2.5) & (z < F3 + 3.05) & (y < -D) & (x < -W + BIG))
    if bad == 'brackets': keep &= ~(stone & (y < -D - .3) & (z > F3 - 1.9) & (z < F3 - .45))
    if bad == 'iron': keep &= ~(paint & (np.abs(y - YS[2]) < 1.2) & (x < -W - .5) & (z > F5))
    if bad == 'blocks': keep &= ~(stone & (z > F2) & (z < F3 - .4) & (y < -D - .04))
    if bad == 'wall': keep &= ~(stone & (y < TY - .03) & (z > .5) & (z < 3.))
    if bad == 'stairs': keep &= ~(at('HeroStep') & (x < -W - 3.) & (n2 > .9) & (z < FLOOR - .1))
    if bad == 'eave': keep &= ~(stone & (y < -D - .3) & (z > WALL - .1))
    g = [int((keep & at('Glazing') & (y < -D + .5) & (np.abs(x - v) < .7) & (z > f) & (z < f + 3.2)).sum()) for v in XF for f in (F1, F2, F3, F4, F5)] + [int((keep & at('Glazing') & (x < -W + .5) & (np.abs(y - v) < .7) & (z > f) & (z < f + 3.2)).sum()) for v in YS for f in (F1, F2, F3, F4, F5)]; say(min(g) >= 6, f'{len(g)} windows on the two streets, at least {min(g)} triangles each')
    c = float(size[keep & stone & (n2 > .9) & (y < -D - .05) & (x < -W + BIG) & (z > F3 - .02) & (z < F3 + .02)].sum()); say(c > 7., f'the large balcony, {c:.1f} m2 before the avenue'); q = int((keep & stone & (t[:, :, 0].min(1) < -W - 1.) & (t[:, :, 1].min(1) < -D - 1.) & (z > F3 - .5) & (z < F3 + .1)).sum()); say(q > 10, f'it goes round the corner ({q} triangles)'); r = float(size[keep & paint & (n2 > .5) & (z > F3 + 2.5) & (z < F3 + 3.05) & (y < -D) & (x < -W + BIG)].sum()); say(r > 9., f'its tin roof, {r:.1f} m2'); b = int((keep & stone & (y < -D - .3) & (z > F3 - 1.9) & (z < F3 - .45)).sum()); say(b > 60, f'carved brackets ({b} triangles)')
    i = [int((keep & paint & (np.abs(x - v) < 1.2) & (y < -D - .5) & (z > f) & (z < f + 1.1)).sum()) for v in (XF[0], XF[2]) for f in (F4, F5)] + [int((keep & paint & (np.abs(y - v) < 1.2) & (x < -W - .5) & (z > f) & (z < f + 1.1)).sum()) for v in (YS[0], YS[2]) for f in (F4, F5)]; say(min(i) > 60, f'iron balconies on both streets, at least {min(i)} triangles each')
    k = float(size[keep & stone & (z > F2) & (z < F3 - .4) & (y < -D - .04) & (n1 < -.9)].sum()); say(k > 22., f'rough blocks on the second floor, {k:.0f} m2'); w = float(size[keep & stone & (y < TY - .03) & (z > .5) & (z < 3.) & (n1 < -.9)].sum()); say(w > 30., f'rough blocks of the terrace wall, {w:.0f} m2 before the avenue'); t1 = int((keep & at('HeroStep') & (x < -W - 3.) & (n2 > .9) & (z < FLOOR - .1)).sum()); say(t1 > 50, f'stairs to the terrace ({t1} triangles)'); e = float(size[keep & stone & (y < -D - .3) & (z > WALL - .1)].sum()); say(e > 8., f'the red eave, {e:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-W - 7.3, -D - 5.5, .1), (W + 1., D + 3.6, 25.5)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
