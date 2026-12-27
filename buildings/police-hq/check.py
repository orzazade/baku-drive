"""Is PoliceHQ.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/PoliceHQ.glb [hit=<dir>/PoliceHQHit.glb] [measure=1] [own=1] [spoil=windows|strips|lobby|lamps|shield|steps|fence|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import HX, HY, MX, FL, CROWN
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.4, -.5), 'walls': (5., 13.), 'roof edge': (19.4, 19.65)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(60, 1.6, 24, 0., 0., -4.) + check.ring(85, 34., 12, .2, 0., -2.) + [(x, -22., 1.6) for x in (-20., -4., 4., 20.)] + [(0., 10., 1.6), (-8., 20., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; f = y < -HY + 1.
    if bad == 'windows': keep &= ~(at('Glazing') & f & (x > 8.) & (x < 19.) & (z > 8.) & (z < 11.))
    if bad == 'strips': keep &= ~(at('Glazing') & f & (np.abs(x) < 1.))
    if bad == 'lobby': keep &= ~at('Glass')
    if bad == 'lamps': keep &= ~at('Lamp')
    if bad == 'shield': keep &= ~(at('HeroPaint') & (np.abs(x) < 1.) & (z > 17.7) & (y < -16.))
    if bad == 'steps': keep &= ~(at('HeroStep') & (z > .25))
    if bad == 'fence': keep &= ~((y < -25.) & (x > 3.))
    g = keep & at('Glazing') & f & (N[:, 1] < -.9); rows = [int((g & (np.abs(z - v - 1.8) < .3) & (np.abs(x) > 7.4) & (np.abs(x) < 18.8)).sum())//2 for v in FL]; say(rows == [8]*4, f'windows in the white fields of the front, floor by floor: {rows} (8 each)')
    a = float(size[g & (np.abs(x) < 1.)].sum()); say(a > 18., f'glass strip in the middle of {a:.0f} m2'); a = float(size[keep & at('Glass') & (N[:, 1] < -.9)].sum()); say(a > 30., f'lobby glass of {a:.0f} m2'); say(int((keep & at('Lamp')).sum()) > 500, 'the lit name and the lamps are there')
    a = float(size[keep & at('HeroPaint') & (np.abs(x) < 1.) & (z > 17.7) & (N[:, 1] < -.9) & (y < -16.)].sum()); say(a > 2., f'plain shield of {a:.1f} m2'); q = keep & (y < -26.) & (N[:, 1] < -.9); a = [float(size[q & (k*x > 2.6)].sum()) for k in (-1, 1)]; say(min(a) > 40., f'fence on both sides of the way, {a[0]:.0f} and {a[1]:.0f} m2')
    e = [round(float(v), 2) for v in np.unique(np.round(z[keep & at('HeroStep') & (N[:, 2] > .9)], 2))] if 'HeroStep' in names else []; say(len(e) == 3, f'three steps before the entrance: {e}')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3.1, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'walls' in LINES else {}, EYES, ((-30.6, -26.4, .1), (30.6, 15.7, 19.)), solid=('HeroStone', 'HeroPaint'), more=more, hull_slack=2.)
