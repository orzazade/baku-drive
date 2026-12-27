"""Is DomeHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/DomeHouse.glb [hit=<dir>/DomeHouseHit.glb] [measure=1] [own=1] [spoil=gates|clock|domes|round|railing|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import HX, HY, TW, EAVE, DY
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.5, -1.), 'walls': (5., 6.6), 'roof edge': (11.1, 11.25)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(40, 1.6, 24, 0., 0., -3.) + check.ring(60, 34., 12, .2, 0., -3.) + [(x, -18., 1.6) for x in (-11., -4., 4., 11.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); f = c[:, 1] < -HY + .8; tx = HX - TW/2; z = c[:, 2]
    if bad == 'gates': keep &= ~(at('HeroWood') & (c[:, 0] > 8.))
    if bad == 'clock': keep &= ~(at('HeroPaint') & f & (np.abs(c[:, 0]) < 1.5) & (z > 11.5))
    if bad == 'domes': keep &= ~(at('HeroRoof') & (c[:, 0] < -8.))
    if bad == 'round': keep &= ~(at('HeroGlass') & (z > 12.) & (c[:, 0] > 8.))
    if bad == 'railing': keep &= ~(at('HeroPaint') & (np.hypot(c[:, 0], c[:, 1] - DY) > 6.8) & (np.hypot(c[:, 0], c[:, 1] - DY) < 7.1) & (z > EAVE + 3.))
    w = c[keep & at('HeroWood') & f & (z < 4.)][:, 0]; d = [round(float(np.median(w[(w > a) & (w < e)])), 1) for a, e in ((-15., -8.), (-7., 0.), (0., 7.), (8., 15.)) if ((w > a) & (w < e)).any()]; say(len(d) == 4, f'timber gates at {d} m from the middle')
    q = keep & at('HeroPaint') & f & (np.hypot(c[:, 0], z - EAVE - 2.47) < 1.15); a = float(size[q & (N[:, 1] < -.9)].sum()); say(a > 3.5, f'clock face of {a:.1f} m2 in the gable')
    tops = [float(P[F[keep & at('HeroRoof') & (np.abs(c[:, 0] - x) < 3.2)]].reshape(-1, 3)[:, 2].max(initial=0.)) for x in (-tx, 0., tx)]; say(min(tops) > 18., f'domes end at {[round(v, 1) for v in tops]} m')
    g = keep & at('HeroGlass') & (z > 12.); r = [bool((g & (np.abs(c[:, 0] - x) < TW/2 + .1) & (N @ np.array(v, float) > .9)).any()) for x in (-tx, tx) for v in ((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0))]; say(all(r), f'{sum(r)} round windows in the towers, one to each side')
    p = keep & at('HeroPaint') & (np.abs(np.hypot(c[:, 0], c[:, 1] - DY) - 6.98) < .1) & (z > EAVE + 3.); n = len(set(np.round(np.arctan2(c[p, 1] - DY, c[p, 0])*64/6.2831853).astype(int) % 64)); say(n == 64, f'railing round the wide dome, {n} of 64 pieces')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3.1, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'walls' in LINES else {}, EYES, ((-15., -12.6, .1), (15., 12., 11.)), solid=('HeroStone', 'HeroRoof', 'HeroWood'), more=more, hull_slack=1.4)
