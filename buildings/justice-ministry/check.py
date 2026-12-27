"""Is JusticeMinistry.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/JusticeMinistry.glb [hit=<dir>/JusticeMinistryHit.glb] [measure=1] [own=1] [spoil=doors|tall|roof|windows|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import OUT, MID, PUSH, EAVE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.5, -1.), 'walls': (5.6, 11.3), 'roof edge': (16.4, 16.8)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(62, 1.6, 24, 0., 0., -6.) + check.ring(90, 40., 12, .2, 0., -6.) + [(x, -46., 1.6) for x in range(-38, 28, 8)] + [(x, -37., 1.6) for x in (-20., -8., 4.)] + [(-10., -5., 1.6), (5., -2., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); y = OUT[0][1]
    if bad == 'doors': keep &= ~at('HeroWood')
    if bad == 'tall': keep &= ~(at('HeroPane') & (c[:, 2] > 5.) & (c[:, 2] < 10.5) & (np.abs(c[:, 0] - MID) < 6.))
    if bad == 'windows': keep &= ~(at('HeroPane') & (c[:, 2] > 12.) & (c[:, 0] > MID + 8))
    if bad == 'roof': keep &= ~at('HeroRoof')
    front = keep & at('HeroPane') & (N[:, 1] < -.9) & (c[:, 1] < y + .6) & (size > .1); n = lambda a, b, q: int((front & (c[:, 2] > a) & (c[:, 2] < b) & q).sum())//2; wing = np.abs(c[:, 0] - MID) > 8.; rows = [n(a, b, wing) for a, b in ((1.8, 4.), (5.6, 7.9), (9., 11.4), (12.6, 14.9))]
    say(rows == [12]*4, f'windows of the two wings of the front, floor by floor: {rows} (12 each)'); q = n(5.4, 10.2, ~wing); say(q == 3, f'{q} tall windows in the middle'); q = n(12.6, 14.9, ~wing); say(q == 6, f'{q} small pointed windows over them')
    w = c[keep & at('HeroWood')]; d = sorted({round(float(v)/4)*4 for v in w[:, 0] - MID}) if len(w) else []; say(d == [-4, 0, 4], f'doors at {d} m from the middle'); r = P[F[keep & at('HeroRoof')]].reshape(-1, 3); say(len(r) > 0 and 19.5 < r[:, 2].max() < 21., f'ridge of the red roof {r[:, 2].max() if len(r) else 0:.2f} m')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3.1, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'walls' in LINES else {}, EYES, ((-36., -31., .1), (35., 21., 19.)), solid=('HeroStone', 'HeroStep', 'HeroRoof', 'HeroWood'), more=more, hull_slack=1.4)
