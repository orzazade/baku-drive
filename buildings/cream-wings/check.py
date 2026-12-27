"""Is CreamWings.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CreamWings.glb [hit=<dir>/CreamWingsHit.glb] [measure=1] [own=1] [spoil=glass|arches|columns|wave|dormers|roof|fence|hall|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import W, MID, D0, D1, FACE, F1, F2, F3, EAVE, COLS, FENCE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'halls': (.6, 5.3), 'floors': (7., 16.5), 'roof edge': (16.8, 17.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(60, 1.6, 24) + check.ring(76, 40., 12, .2) + [(x, -29., 1.6) for x in (-18., -8., 0., 8., 18.)] + [(-27., y, 1.6) for y in (-8., 2.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, metal = at('HeroStone'), at('HeroMetal'); mid = np.abs(x) < MID; front = (n1 < -.9) & (y < FACE + .6)
    if bad == 'glass': keep &= ~(at('Glazing') & (z > F2) & (z < F3))
    if bad == 'arches': keep &= ~(at('Glazing') & (y < FACE + .6) & (z < 6.) & (x < -MID))
    if bad == 'columns': keep &= ~(stone & (np.hypot(x - COLS[1], y - D0 - .55) < .7) & (z < 5.9))
    if bad == 'wave': keep &= ~(stone & (z > 20.6))
    if bad == 'dormers': keep &= ~(at('Glazing') & (z > EAVE) & (np.abs(x) > MID))
    if bad == 'roof': keep &= ~(at('HeroRoof') & (z > EAVE - .1))
    if bad == 'fence': keep &= ~(at('HeroPaint') & (y < FENCE + .4))
    if bad == 'hall': keep &= ~at('Glass')
    g = [float(size[keep & at('Glazing') & front & mid & (z > f) & (z < f + 3.4)].sum()) for f in (F1, F2, F3)]; say(min(g) > 55., f'dark glass in each of the three floors, at least {min(g):.0f} m2'); a = [float(size[keep & at('Glazing') & front & (z < 6.) & (x*q > MID)].sum()) for q in (-1, 1)]; say(min(a) > 28., f'high arched windows in both wings, at least {min(a):.0f} m2')
    k = [int((keep & stone & (np.hypot(x - q, y - D0 - .55) < .7) & (z < 5.9)).sum()) for q in COLS]; say(min(k) > 300, f'four round columns, at least {min(k)} triangles each'); v = [float(P[F[keep & stone & (np.abs(x - q) < .6) & (y < D0 + .3)]][..., 2].max()) for q in (0., MID - .8)]; say(v[0] - v[1] > .5, f'the edge over the glass is wavy, {v[0]:.2f} m in the middle and {v[1]:.2f} m near the end')
    q = [int((keep & at('Glazing') & (y < FACE + 1.) & (z > EAVE) & (z < EAVE + 2.5) & w).sum()) for w in (x < -MID, x > MID, mid)]; say(q[0] >= 4 and q[1] >= 4 and q[2] >= 18, f'arched dormers left and right, nine small windows over the glass ({q} triangles)'); r = float(size[keep & at('HeroRoof') & (z > EAVE - .1)].sum()); say(r > 1200., f'the dark steep roof, {r:.0f} m2')
    b = int((keep & at('HeroPaint') & (y < FENCE + .4)).sum()); say(b > 2000, f'iron bars of the fence ({b} triangles)'); e = float(size[keep & at('Glass') & (n1 < -.9)].sum()); say(e > 14., f'glass of the entrance hall, {e:.0f} m2'); free = int(((x > -19.4) & (x < -12.6) & (y < D0 - 3.) & (z > .1)).sum()); say(free == 0, f'the gate is open ({free} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-22., -34.2, .1), (22., 24.2, 21.95)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
