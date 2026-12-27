"""Is CypressHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CypressHouse.glb [hit=<dir>/CypressHouseHit.glb] [measure=1] [own=1] [spoil=windows|stone|iron|blocks|niche|cornice|door|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F1, F2, F3, WALL, EAVE, W, D, LONG
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (.7, 3.), 'floors': (4.5, 14.), 'roof edge': (15.8, 15.95)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(40, 1.6, 24) + check.ring(60, 34., 12, .2) + [(x, -16., 1.6) for x in (-12., 0., 12.)] + [(-24., -4., 1.6), (-24., 5., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone = at('HeroStone'); ROWS = [F1, F2, F3]; LX = {k: [m - W for q, m in LONG if q == k] for k in 'WBIA'}; out = y < -D - .5
    if bad == 'windows': keep &= ~(at('Glazing') & (y < -D + .5) & (z > F3))
    if bad == 'stone': keep &= ~(stone & (np.abs(x - LX['B'][0]) < 1.6) & out & (z > F2 - .2) & (z < F2 + 1.1))
    if bad == 'iron': keep &= ~(at('HeroPaint') & (np.abs(x - LX['I'][1]) < 1.6) & out & (z > F3))
    if bad == 'blocks': keep &= ~(stone & (y < -D - .03) & (y > -D - .04) & (z > F2 + .5) & (z < F2 + 2.))
    if bad == 'niche': keep &= ~((np.abs(x - LX['A'][0]) < 1.3) & (y > -D + .5) & (y < -D + 1.5) & (z > F2 + .1))
    if bad == 'cornice': keep &= ~(stone & (y < -D - .3) & (z > WALL) & (z < EAVE + .1))
    if bad == 'door': keep &= ~(at('HeroStep') & (x < -W))
    a = [int((keep & at('Glazing') & (y < -D + .5) & (np.abs(x - v) < .7) & (z > f) & (z < f + 3.2)).sum()) for v in LX['W'] + LX['B'] + LX['I'] for f in ROWS]; say(min(a) >= 6, f'a window in each row on each floor, at least {min(a)} triangles')
    c = [int((keep & stone & (np.abs(x - v) < 1.6) & out & (z > f - .2) & (z < f + 1.1)).sum()) for v in LX['B'] for f in ROWS] + [int((keep & stone & (np.abs(x - v) < 1.6) & out & (z > F1 - .2) & (z < F1 + 1.1)).sum()) for v in LX['I']]; say(min(c) > 250, f'stone balconies, at least {min(c)} triangles each'); i = [int((keep & at('HeroPaint') & (np.abs(x - v) < 1.6) & out & (z > f) & (z < f + 1.1)).sum()) for v in LX['I'] for f in (F2, F3)]; say(min(i) > 250, f'iron balconies, at least {min(i)} triangles each')
    b = float(size[keep & stone & (y < -D - .03) & (y > -D - .04) & (n1 < -.9)].sum()); say(b > 330., f'cut blocks on the long front, {b:.0f} m2'); g = float(size[keep & at('Glazing') & (np.abs(x - LX['A'][0]) < 1.3) & (y > -D + .5) & (y < -D + 1.5) & (z > F2)].sum()); say(g > 4., f'glass in the arched niche, {g:.1f} m2')
    k = float(size[keep & stone & (y < -D - .3) & (z > WALL) & (z < EAVE + .1)].sum()); say(k > 25., f'the deep cornice, {k:.0f} m2'); d = int((keep & at('HeroStep') & (x < -W)).sum()); say(d > 20, f'steps before the door ({d} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-19., -8.4, .1), (18.6, 8.2, 19.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
