"""Is SeaPalace.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SeaPalace.glb [hit=<dir>/SeaPalaceHit.glb] [measure=1] [own=1] [spoil=arch|columns|dome|brick|corners|dormers|wall|windows|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import W, F as FR, MID, PAV, F1, F2, F3, F4, EAVE, ROOF, DRUM, DOME, WALL
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'garden wall': (.3, 3.3), 'floors': (5., 18.), 'eave': (18.7, 19.6), 'roof edge': (31.8, 36.)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(85, 1.6, 24) + check.ring(100, 60., 12, .2) + [(x, -46., 1.6) for x in (-34., -17., 0., 17., 34.)] + [(-46., y, 1.6) for y in (-24., -14.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, roof, g, iron = at('HeroStone'), at('HeroRoof'), at('Glazing'), at('HeroPaint'); f = n1 < -.9
    if bad == 'arch': keep &= ~(at('Glass') & (z > F2))
    if bad == 'columns': keep &= ~(stone & (np.abs(np.abs(x) - 6.55) < 2.5) & (y < FR - .2) & (z > F1 + 3.) & (z < EAVE - 1.7))
    if bad == 'dome': keep &= ~(roof & (z > DRUM + .3) & (np.abs(x) < 9.))
    if bad == 'brick': keep &= ~(g & (z > EAVE + 1.4) & (z < DRUM) & (np.abs(x) < 4.))
    if bad == 'corners': keep &= ~(roof & (t[..., 2].max(1) > ROOF + .2) & (x > 30.))
    if bad == 'dormers': keep &= ~(g & (z > EAVE) & (z < EAVE + 2.) & (x < -MID))
    if bad == 'wall': keep &= ~(stone & (y < WALL + .7) & (x > 3.))
    if bad == 'windows': keep &= ~(g & f & (z > F2) & (z < F3) & (x > MID))
    a = float(size[keep & at('Glass') & f & (z > F2)].sum()); say(a > 38., f'glass of the giant arch, {a:.0f} m2'); c1 = [int((keep & stone & (np.hypot(x - q*6.55 - d, y - FR + .78) < .8) & (z > F1 + 3.) & (z < EAVE - 1.7)).sum()) for q in (-1, 1) for d in (-1.95, 0., 1.95)]; say(min(c1) > 100, f'six giant columns, at least {min(c1)} triangles'); h1 = [float(size[keep & roof & (z > DRUM + .3) & (z < DOME) & k & (np.abs(x) < 9.)].sum()) for k in (n1 < -.05, n1 > .05, n0 < -.05, n0 > .05)]; say(min(h1) > 90., f'silver dome with four sides, at least {min(h1):.0f} m2 each')
    b = int((keep & g & (z > EAVE + 1.4) & (z < DRUM) & (np.abs(x) < 4.) & f).sum()); say(b >= 6, f'three windows in the brick storey ({b} triangles)'); k = [float(P[F[keep & roof & (np.abs(x - q) < 2.6) & (y < FR + 5.5)]][..., 2].max()) for q in (-W + PAV/2, W - PAV/2)]; say(min(k) > EAVE + 5., f'small curved roofs on both corners, {min(k):.1f} m'); r = [int((keep & g & f & (z > EAVE) & (z < EAVE + 2.) & w).sum()) for w in (x < -MID, x > MID)]; say(min(r) >= 14, f'seven round topped roof windows on each side ({r} triangles)')
    w = [float(size[keep & stone & f & (y < WALL + .1) & (x*q > 3.)].sum()) for q in (-1, 1)]; say(min(w) > 120., f'garden wall on both sides of the gate, at least {min(w):.0f} m2'); v = [float(size[keep & g & f & (z > p) & (z < q) & (x*j > MID)].sum()) for p, q in ((F1, F2), (F2, F3), (F3, F4), (F4, EAVE)) for j in (-1, 1)]; say(min(v) > 16., f'seven windows on every floor of both wings, at least {min(v):.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-39.2, -39.2, .1), (39.4, 30.6, 37.3)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
