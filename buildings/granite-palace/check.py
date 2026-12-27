"""Is GranitePalace.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GranitePalace.glb [hit=<dir>/GranitePalaceHit.glb] [measure=1] [own=1] [spoil=arches|rough|cornice|attic|granite|steps|lamps|fence|shield|hedge|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import W, D, WING, BACK, OUT, FENCE, TER, LEDGE, CORN
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'terrace': (.3, 1.2), 'upper floors': (6., 17.), 'main cornice': (19.2, 20.4), 'roof edge': (24.6, 25.5)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(75, 1.6, 24) + check.ring(90, 50., 12, .2) + [(x, -38., 1.6) for x in (-16., -8., 0., 8., 16.)] + [(-28., y, 1.8) for y in (-20., 0., 20.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, step, paint, g = at('HeroStone'), at('HeroStep'), at('HeroPaint'), at('Glazing'); f, l = n1 < -.9, n0 < -.9
    if bad == 'arches': keep &= ~(g & f & (z > 12.) & (z < 15.7) & (y < -D + 1.))
    if bad == 'rough': keep &= ~(stone & f & (z > TER + .6) & (z < LEDGE - .1) & (y < -D - .06))
    if bad == 'cornice': keep &= ~(stone & (z > CORN - .6) & (z < CORN + .7) & (y < -D - .55))
    if bad == 'attic': keep &= ~(g & (z > CORN + 1.))
    if bad == 'granite': keep &= ~(step & f & (y < OUT + .2))
    if bad == 'steps': keep &= ~(step & (np.abs(x) < 5.) & (n2 > .9) & (y < -D - 2.7))
    if bad == 'lamps': keep &= ~(at('Lamp') & (x > 10.))
    if bad == 'fence': keep &= ~(paint & (np.abs(x - FENCE) < .8))
    if bad == 'shield': keep &= ~(stone & (np.abs(x) < .8) & (z > 14.5) & (z < 16.3) & (y < -D + BACK))
    if bad == 'hedge': keep &= ~at('HeroLeaf')
    a = [float(size[keep & g & f & (z > 12.) & (z < 15.7) & (y < -D + 1.) & (np.abs(x - q) < 2.6)].sum()) for q in (-W + WING/2, W - WING/2)]; say(min(a) > 6., f'glass in the two blind arches of the front, at least {min(a):.1f} m2'); r = [float(size[keep & stone & k & (z > TER + .6) & (z < LEDGE - .1)].sum()) for k in (f & (y < -D - .06), l & (x < -W - .06))]; say(r[0] > 35. and r[1] > 90., f'rough foot, {r[0]:.0f} m2 on the avenue and {r[1]:.0f} m2 on the side street')
    c1 = int((keep & stone & (z > CORN - .6) & (z < CORN + .7) & (y < -D - .55)).sum()); say(c1 >= 12, f'main cornice stands out ({c1} triangles)'); u = float(size[keep & g & (z > CORN + 1.) & (f | l)].sum()); say(u > 40., f'windows over the cornice, {u:.0f} m2'); q = float(size[keep & step & f & (y < OUT + .2)].sum()); say(q > 35., f'granite wall, {q:.0f} m2'); s = len(set(np.round(z[keep & step & (np.abs(x) < 5.) & (n2 > .9) & (y < -D - 2.7)], 2))); say(s >= 9, f'{s} steps before the door')
    m = keep & at('Lamp'); k = [int((m & (np.abs(x - q) < 1.4)).sum()) for q in (-W - .22, -6.88, 6.88, W + .22)]; say(min(k) > 300, f'four lamp pillars with white balls, at least {min(k)} triangles each'); i = int((keep & paint & (np.abs(x - FENCE) < .8)).sum()); say(i > 8000, f'iron fence ({i} triangles)'); v = int((keep & stone & (np.abs(x) < .8) & (z > 14.5) & (z < 16.3) & (y < -D + BACK - .1)).sum()); say(v > 20, f'plain shield over the door ({v} triangles)'); e = float(size[keep & at('HeroLeaf')].sum()); say(e > 40., f'hedge, {e:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-25., -34.6, .1), (20.8, 28.6, 27.2)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
