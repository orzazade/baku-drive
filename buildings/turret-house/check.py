"""Is TurretHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TurretHouse.glb [hit=<dir>/TurretHouseHit.glb] [measure=1] [own=1] [spoil=turret|columns|balconies|gable|shops|roof|dome|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, FLOORS as ROWS, YF, W, FRONT, SIDE, F1, F4, PAR, DOME, TX, TY, R
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'floors': (7., 20.), 'roof edge': (22.3, 22.9)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(46, 1.6, 24) + check.ring(70, 40., 12, .2) + [(x, -20., 1.6) for x in (-12., 0., 12.)] + [(24., -14., 1.6), (24., 0., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone = at('HeroStone'); PC = [v + d for v in FRONT[0] for d in (-.52, .52)]; T = lambda s: (np.hypot(x - s*TX, y - TY) < R + .1)
    if bad == 'turret': keep &= ~(at('Glazing') & (x > TX + .5) & (y < TY) & (z > 14.) & (z < 17.))
    if bad == 'columns': keep &= ~(stone & (np.abs(x - 3.6) < 1.) & (y < YF - .05) & (z > F4 + .8) & (z < EAVE - .5))
    if bad == 'balconies': keep &= ~(at('HeroPaint') & (np.abs(x + 9.95) < 1.7) & (y < YF - .5) & (z < 8.))
    if bad == 'gable': keep &= ~((z > PAR + 1.) & (np.abs(x) < 5.) & (y < YF + .8))
    if bad == 'shops': keep &= ~(at('Glass') & (np.abs(x) < 2.5))
    if bad == 'roof': keep &= ~(at('HeroRoof') & (z < PAR + 3.6) & (np.abs(x) < 13.) & (y < 0))
    if bad == 'dome': keep &= ~((z > DOME + .3) & (x < -10.))
    a = [int((keep & at('Glazing') & T(s) & (s*x > TX) & (y < TY) & (z > f + .4) & (z < f + 3.1)).sum()) for s in (-1, 1) for f in ROWS]; say(min(a) >= 12, f'windows round the corner on each floor of both turrets, at least {min(a)} triangles')
    c = [int((keep & stone & (np.abs(x - v) < .45) & (y < YF - .05) & (z > F4 + .8) & (z < EAVE - .5)).sum()) for v in PC]; say(min(c) > 100, f'{len(PC)} round columns on the top floor of the front, at least {min(c)} triangles each')
    q = [int((keep & at('HeroPaint') & (np.abs(x - v) < w/2 + .7) & (y < YF - .5) & (z > F1) & (z < 8.)).sum()) for v, w in FRONT[1]]; say(min(q) > 200, f'iron rails on five balconies, at least {min(q)} triangles')
    g = int((keep & (z > PAR + 1.) & (np.abs(x) < 5.) & (y < YF + .8)).sum()); say(g > 600, f'the curved gable ({g} triangles)'); k = [float(size[keep & at('Glass') & (np.abs(x - v) < 2.2) & (n1 < -.9)].sum()) for v, _ in FRONT[1]]; say(min(k) > 9., f'glass of the shops, at least {min(k):.1f} m2 each')
    r = float(size[keep & at('HeroRoof') & (z < PAR + 3.6) & (np.abs(x) < 13.) & (y < 0) & (n1 < -.3)].sum()); say(r > 40., f'the slope of the roof to the avenue, {r:.0f} m2'); d = [int((keep & (z > DOME + .3) & (s*x > 10.)).sum()) for s in (-1, 1)]; say(min(d) > 1200, f'domes, lanterns and spires on both turrets, at least {min(d)} triangles')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-17.6, -9.6, .1), (17.6, 8.6, 34.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
