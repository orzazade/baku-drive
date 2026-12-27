"""Is GlassbaseTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GlassbaseTower.glb [hit=<dir>/GlassbaseTowerHit.glb] [measure=1] [own=1] [spoil=hall|loggias|windows|belt|garden|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import FLAT, EAVE, DECK, HIGH, N as FLOORS, BELT, SAND
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-6.8, -5.), 'base': (4.3, 9.9), 'flats': (20., 50.), 'roof edge': (54.7, 55.2)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(62, 1.6, 24, 0., -2., 4.) + check.ring(110, 60., 12, .2, -4., 4.) + [(x, -20., 1.6) for x in (-30., -15., 0., 15.)] + [(-46., -8., 1.6), (-18., 24., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T
    if bad == 'hall': keep &= ~(at('Glass') & (x < 4.))
    if bad == 'loggias': keep &= ~(at('HeroStone') & (y < -10.9) & (z > 30.) & (z < 34.))
    if bad == 'windows': keep &= ~(at('Glazing') & (z > 40.) & (y < -9.))
    if bad == 'belt': keep &= ~(at('HeroMetal') & (z > 9.5))
    if bad == 'garden': keep &= ~(at('HeroStone') & (z < 4.))
    q = keep & at('Glass') & (N[:, 1] < -.9); a = float(size[q].sum()); say(a > 200., f'{a:.0f} m2 of glass before the hall on Tabriz street')
    top = [DECK + k*HIGH for k in range(FLOORS)]; e = keep & at('HeroStone') & (y < -10.95) & (N[:, 1] < -.7); n = [int((e & (np.abs(z - v - .4) < .5)).sum()) for v in top]; say(min(n) >= 4, f'round parapets on {sum(k >= 4 for k in n)} of {FLOORS} floors'); g = [int((keep & at('Glazing') & (y < -8.) & (N[:, 1] < -.9) & (z > v) & (z < v + HIGH)).sum()) for v in top]; say(min(g) >= 6, f'windows to the street on every floor, at least {min(g)//2}')
    w = P[F[keep & at('HeroMetal')]].reshape(-1, 3); say(len(w) and abs(w[:, 2].max() - SAND[1]) < .1, f'sand coloured belt ends at {w[:, 2].max():.2f} m'); d = keep & at('HeroStone') & (z < 3.7) & (x < -24.); say(float(size[d].sum()) > 80., f'garden wall of {float(size[d].sum()):.0f} m2 at the crossing')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -6.4, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'base' in LINES else {}, EYES, ((-33., -11.5, .1), (25., 26., 54.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
