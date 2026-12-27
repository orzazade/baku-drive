"""Is KhataiMall.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/KhataiMall.glb [hit=<dir>/KhataiMallHit.glb] [measure=1] [own=1] [spoil=round|windows|street|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
from math import hypot
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, mall as w
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.7, -1.), 'podium': (8., 14.9), 'towers': (31., 51.)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(72, 1.6, 24, 0., 16., 18.) + check.ring(110, 50., 12, .2, 16., 18.) + check.ring(90, 95., 8, .1, 16., 18.) + [(x, -26., 1.6) for x in range(-24, 72, 12)] + [(0., 18., 1.6), (30., 19., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F].copy(); c = t.mean(1); keep = np.ones(len(F), bool)
    if bad == 'round': k = (np.hypot(c[:, 0] - 52.5, c[:, 1] - 8.5) < 15) & (c[:, 2] > 31); t[k, :, 0] += 1.
    if bad == 'windows': keep &= ~(at('HeroPane') & (c[:, 2] > 40) & (c[:, 1] > 20))
    for i, (m, q) in enumerate(w.TOWERS):
        k = keep & at('HeroStep') & (c[:, 2] > 31) & (c[:, 2] < w.TOP - 1.2) & (np.hypot(c[:, 0] - m[0], c[:, 1] - m[1]) < 17); r = np.hypot(t[k][:, :, 0] - m[0], t[k][:, :, 1] - m[1]); say(k.any() and abs(r.max() - w.R) < .02, f'tower {i + 1} is round about its middle, {r.max():.2f} m')
        n = int((keep & at('HeroPane') & (c[:, 2] > 31) & (np.hypot(c[:, 0] - m[0], c[:, 1] - m[1]) < 17)).sum())//2; say(n == 12*5 or n == 12*6, f'tower {i + 1} has {n} windows over the square blocks')
    low = t[keep & (c[:, 2] < 5.)][:, :, 1].min() - (6. if bad == 'street' else 0.); say(low > -15.5, f'nothing under 5 m reaches further to the avenue than {-low:.1f} m from the middle of the tower (its edge is at 18.5)'); z = P[:, 2].min() if bad != 'foot' else 0.; say(z < -3.5, f'goes down to {z:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'towers' in LINES else {}, EYES, ((-35., -12., .1), (66., 54., 54.)), solid=('HeroStone', 'HeroStep', 'HeroPaint', 'HeroGlass'), more=more, hull_slack=1.3)
