"""Is WhiteTowers.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WhiteTowers.glb [hit=<dir>/WhiteTowersHit.glb] [measure=1] [own=1] [spoil=round|ribbons|windows|glass|porch|roof|recess|door|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F0, FLOOR, FLOORS, PLAIN, EAVE, TOP, LOWTOP, W, F as FY, B, IN, MID, SPLIT
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (.5, 3.5), 'tower': (20., 21.), 'ribbons': (35.2, 36.), 'low': (44., 44.1), 'roof': (49.8, 50.3)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = [(0.0, -52.0, 1.7), (66.0, -52.0, 2.0), (-105.0, -6.0, 4.0), (105.0, -6.0, 4.0), (15.0, -41.0, 1.7), (0.0, 70.0, 20.0), (70.0, 85.0, 75.0), (-70.0, 85.0, 75.0)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone = at('Glazing'), at('Glass'), at('HeroStone'); lvl = lambda k: (z > F0 + FLOOR*k) & (z < F0 + FLOOR*(k + 1)); left, right = x < 0, x > 0; ends = abs(x) > W - .5
    if bad == 'round': keep &= ~(g & (y < FY - .3) & (x > 16.) & (x < 22.) & (z > 20.) & (z < 24.))
    if bad == 'ribbons': keep &= ~(g & ends & left & (y > B - SPLIT - 18.) & (z > 40.) & (z < 43.))
    if bad == 'windows': keep &= ~(g & (y < FY) & (abs(x) < 8.) & (z > 30.) & (z < 34.))
    if bad == 'glass': keep &= ~(gl & (x > 10.) & (y < FY + 2.))
    if bad == 'porch': keep &= ~(stone & (y < FY - 1.8) & (x < -8.) & (z < 4.))
    if bad == 'roof': keep &= ~(at('HeroRoof') & (z > EAVE) & left)
    if bad == 'recess': keep &= ~(stone & (n1 > .9) & (abs(y - MID) < .5) & (z > 20.) & (z < 24.))
    if bad == 'door': keep &= ~(at('HeroMetal') & (abs(x) < 3.5) & (y < FY + 1.3) & (z < 3.4))
    a = [float(size[keep & g & (y < FY - .3) & (abs(x) > 16.) & (abs(x) < 22.) & s & lvl(k)].sum()) for s in (left, right) for k in range(FLOORS)]; say(min(a) > 9., f'round blue strip beside the middle on both sides, at least {min(a):.0f} m2 in each of {FLOORS} floors')
    r = [float(size[keep & g & ends & s & (abs(n0) > .5) & (y < B - SPLIT) & lvl(k)].sum()) for s in (left, right) for k in range(PLAIN, FLOORS)]; say(min(r) > 45., f'blue ribbons at both ends, at least {min(r):.0f} m2 in each of six floors')
    w = [float(size[keep & g & (n1 < -.9) & (y < FY - 1.) & (abs(x) < 8.) & lvl(k)].sum()) for k in range(1, FLOORS)]; say(min(w) > 5., f'five windows in every floor over the porch, at least {min(w):.1f} m2')
    v = [float(size[keep & gl & s & (n1 < -.9) & (y < FY + 2.)].sum()) for s in (left, right)]; say(min(v) > 200., f'glass foot, at least {min(v):.0f} m2 in each half'); p = [float(size[keep & stone & (y < FY - 1.8) & (abs(x - m) < 1.2) & (z > .5) & (z < 3.8)].sum()) for m in (-15.2, -9.6, -4.6, 4.6, 9.6, 15.2)]; say(min(p) > 12., f'six pairs of round columns, at least {min(p):.0f} m2 each')
    o = [float(size[keep & at('HeroRoof') & (z > EAVE) & (n2 > .9) & s].sum()) for s in (left, right)]; say(min(o) > 700., f'flat roof, at least {min(o):.0f} m2 in each half'); q = [float(size[keep & stone & (n1 > .9) & (abs(y - MID) < .5) & (z > e) & (z < e + 4.)].sum()) for e in np.arange(4., 48., 4.)]; say(min(q) > 60., f'wall of the recess at the back, at least {min(q):.0f} m2 every four metres')
    d = float(size[keep & at('HeroMetal') & (abs(x) < 3.5) & (y < FY + 1.3) & (z < 3.4)].sum()); say(d > 25., f'doors under the porch, {d:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof' in LINES else {}, EYES, ((-44., -31., -4.), (44., 15., 56.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
