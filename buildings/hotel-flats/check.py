"""Is HotelFlats.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HotelFlats.glb [hit=<dir>/HotelFlatsHit.glb] [measure=1] [own=1] [spoil=shops|windows|balconies|canopy|words|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, FLOORS, D, W
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.3, -.5), 'halls': (1., 4.), 'stone floor': (5.6, 8.6), 'flats': (12., 50.), 'roof edge': (52.0, 52.9)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(62, 1.6, 24) + check.ring(110, 60., 12, .2) + [(x, -D - 9., 1.6) for x in (-14., -6., 2., 9.)] + [(W + 8., y, 1.6) for y in (-20., -4., 12.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T
    if bad == 'shops': keep &= ~(at('Glass') & (x > W - 1.) & (y > 0.))
    if bad == 'windows': keep &= ~(at('Glazing') & (x > W - 1.) & (z > 40.))
    if bad == 'balconies': keep &= ~(at('HeroStone') & (x > W + .8) & (z > 30.) & (z < 34.))
    if bad == 'canopy': keep &= ~(at('HeroPaint') & (y < -D - 1.) & (z > 4.) & (z < 4.6))
    if bad == 'words': keep &= ~(at('Lamp') & (z > 4.6))
    glass = keep & at('Glass'); a = [float(size[glass & q].sum()) for q in ((N[:, 1] < -.9) & (y < 1 - D), (N[:, 0] > .9) & (x > W - 1.) & (y < 0), (N[:, 0] > .9) & (x > W - 1.) & (y > 0), (N[:, 0] < -.9) & (x < 1. - W))]; say(a[0] > 45 and min(a[1:3]) > 55 and a[3] > 28, f'shop glass: {a[0]:.0f} m2 to the street, {a[1] + a[2]:.0f} m2 on the side of the hotel, {a[3]:.0f} m2 round the corner of the market')
    e = [int((keep & at('Glazing') & (N[:, 0] > .9) & (x > W - 2.) & (z > v) & (z < v + g)).sum()) for v, g in FLOORS]; say(min(e) >= 26, f'windows on every one of {len(FLOORS)} floors over the shops, at least {min(e)//2} on the side of the hotel')
    b = [int((keep & at('HeroStone') & (x > W + .8) & (np.abs(z - v - .5) < .6)).sum()) for v, _ in FLOORS]; say(min(b) >= 12, f'balconies on {sum(v >= 12 for v in b)} of {len(FLOORS)} floors of that side')
    r = float(size[keep & at('HeroPaint') & (N[:, 2] < -.9) & (y < -D - .1) & (z > 4.1) & (z < 4.3)].sum()); say(r > 28, f'white canopy before the door, {r:.0f} m2'); say((keep & at('Lamp') & (z > 4.6)).sum() > 100, 'the lit word stands on the canopy'); low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3.1, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-W, -D, .1), (W, D, 52.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
