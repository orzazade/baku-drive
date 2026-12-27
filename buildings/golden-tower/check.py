"""Is GoldenTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GoldenTower.glb [hit=<dir>/GoldenTowerHit.glb] [measure=1] [own=1] [spoil=gold|shops|windows|balconies|word|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, DECK, HIGH, N as FLOORS
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.6, -.5), 'base': (5.4, 8.5), 'flats': (20., 58.), 'roof edge': (62.0, 62.5)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(66, 1.6, 24, 0., 0., -8.) + check.ring(115, 60., 12, .2, 0., -6.) + [(x, -46., 1.6) for x in (-16., -5., 5., 16.)] + [(-22., -4., 1.6), (22., 2., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; bay = (np.abs(x) < 3.75) & (y < -19.6) & (z > DECK)
    if bad == 'gold': keep &= ~(at('Glazing') & bay & (z > 40.))
    if bad == 'shops': keep &= ~(at('Glass') & (x > 5.))
    if bad == 'windows': keep &= ~(at('Glazing') & (x > 11.) & (z > 40.))
    if bad == 'balconies': keep &= ~(at('HeroStone') & (x > 11.8) & (z > 30.) & (z < 34.))
    if bad == 'word': keep &= ~at('Lamp')
    top = [DECK + k*HIGH for k in range(FLOORS)]; f = keep & at('Glazing') & (N[:, 1] < -.7); g = [float(size[f & bay & (z > v) & (z < v + HIGH)].sum()) for v in top[1:]]; say(min(g) > 15., f'golden glass on {sum(v > 15 for v in g)} of {FLOORS - 1} floors of the bay, {min(g):.0f} m2 each')
    s = [float(size[keep & at('Glass') & (z < 9.) & (np.abs(x - v) < 3.) & (y < -16.)].sum()) for v in (-16., -13., -8.5, -3., 3., 8.5, 13., 16.)]; say(min(s) > 20., f'high shop windows all round the base, {min(s):.0f} m2 or more in each piece')
    e = [int((keep & at('Glazing') & (N[:, 0] > .9) & (x > 11.) & (z > v) & (z < v + HIGH)).sum()) for v in top]; say(min(e) >= 14, f'windows on every floor of the long side, at least {min(e)//2}'); b = [int((keep & at('HeroStone') & (x > 12.6) & (np.abs(z - v - .5) < .5)).sum()) for v in top]; say(min(b) >= 8, f'balconies on {sum(v >= 8 for v in b)} of {FLOORS} floors of the long side')
    say((keep & at('Lamp')).sum() > 200, 'the lit word stands on the roof edge'); low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3.3, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'base' in LINES else {}, EYES, ((-17.5, -33.4, .1), (17.5, 20.2, 62.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
