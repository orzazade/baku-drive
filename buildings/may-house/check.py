"""Is MayHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MayHouse.glb [hit=<dir>/MayHouseHit.glb] [measure=1] [own=1] [spoil=columns|shops|rooms|dormers|railing|lamps|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import HX, HY, PX, EAVE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.5, -1.), 'walls': (6.8, 10.4), 'roof edge': (16.7, 16.95)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(48, 1.6, 24, 0., 0., -6.) + check.ring(70, 36., 12, .2, 0., -6.) + [(x, -27., 1.6) for x in (-10., -4., 4., 10.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; f = y < -HY + 1.
    if bad == 'columns': keep &= ~(at('HeroStone') & (y < -HY - .55) & (z > 7.6) & (z < 13.) & (x > 0))
    if bad == 'shops': keep &= ~(at('Glass') & (x > 4.))
    if bad == 'rooms': keep &= ~(at('Glazing') & f & (z > 11.) & (z < 14.) & (x < 0))
    if bad == 'dormers': keep &= ~(at('Glazing') & (z > 17.) & (x > 3.))
    if bad == 'railing': keep &= ~(at('HeroPaint') & (y < -HY - 1.2) & (z > 5.6) & (z < 6.7))
    if bad == 'lamps': keep &= ~at('Lamp')
    q = keep & at('HeroStone') & (y < -HY - .6) & (z > 7.6) & (z < 13.) & (N[:, 2] == 0) & (size > .05); d = sorted({round(float(v)*2)/2 for v in x[q & (np.abs(x) < 6.6)]}); g = [bool((q & (np.abs(x - v) < .45)).any()) for v in (-5.72, -2., 2., 5.72)]; say(sum(g) == 4, f'{sum(g)} tall columns before the middle')
    n = lambda k, a, e, o=f: int((keep & at(k) & o & (N[:, 1] < -.9) & (z > a) & (z < e) & (size > .2)).sum())//2
    s = n('Glass', .1, 4.2); say(s == 7, f'{s} shop windows (7), glass before one hall'); a, e = n('Glazing', 5.6, 9.1), n('Glazing', 11., 14.); say((a, e) == (7, 10), f'windows of rooms: {a} on the first floor (7), {e} on the second (10)'); r = n('Glazing', 17.2, 20., y < -HY + 3.); say(r == 5, f'{r} windows in the roof: the gable and 4 dormers')
    p = keep & at('HeroPaint') & (y < -HY - 1.2) & (z > 5.6) & (z < 6.7); w = np.unique(np.round(x[p])) if p.any() else []; say(len(w) >= 12, f'railing of the long balcony over {len(w)} m'); l = int((keep & at('Lamp') & (N[:, 1] < -.9)).sum())//2; say(l == 4, f'{l} lamps on the piers (4)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3.1, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'walls' in LINES else {}, EYES, ((-13.4, -21.2, .1), (13.4, 21.2, 16.)), solid=('HeroStone', 'HeroRoof', 'HeroWood'), more=more, hull_slack=1.4)
