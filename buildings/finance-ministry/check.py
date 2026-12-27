"""Is FinanceMinistry.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/FinanceMinistry.glb [hit=<dir>/FinanceMinistryHit.glb] [measure=1] [own=1] [spoil=columns|windows|door|court|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from palace import OUT, X0, X1, Y0, COURT
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.5, -1.), 'walls': (15.2, 17.), 'roof edge': (22.7, 23.6)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(76, 1.6, 24, 0., 1., -15.) + check.ring(100, 45., 12, .2, 1., -15.) + [(x, -78., 1.6) for x in range(-32, 36, 8)] + [(x, -66., 1.6) for x in (-24., -4., 6., 26.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); mx = (X0 + X1)/2
    if bad == 'columns': keep &= ~((c[:, 1] < Y0 - .9) & (c[:, 1] > Y0 - 1.9) & (c[:, 2] > 7.) & (c[:, 2] < 12.))
    if bad == 'windows': keep &= ~(at('HeroPane') & (c[:, 2] > 10) & (c[:, 2] < 13) & (c[:, 0] > 0))
    if bad == 'door': keep &= ~at('HeroWood')
    if bad == 'court': keep &= ~(at('HeroPane') & (c[:, 0] > COURT[0] - 1) & (c[:, 0] < COURT[1] + 1) & (c[:, 1] > COURT[2] - 1) & (c[:, 1] < COURT[3] + 1))
    front = keep & at('HeroPane') & (N[:, 1] < -.9) & (c[:, 1] < Y0 + .6) & (size > .3); rows = [((c[front, 2] > a) & (c[front, 2] < b)).sum().item()//2 for a, b in ((2., 4.3), (6., 8.6), (10., 12.5), (13.9, 17.), (19., 21.3), (23.9, 26.3))]
    say(min(rows) >= 14, f'windows of the front, floor by floor: {rows} (14 bays and the middle)')
    w = c[keep & at('HeroWood')]; say(len(w) > 0 and w[:, 2].max() > 7.2 and abs(w[:, 0].mean() - mx) < .1 if len(w) else False, 'the door stands in the middle and is 6 m high')
    q = keep & at('HeroStone') & (c[:, 2] > 9.5) & (c[:, 2] < 10.5) & (np.abs(N[:, 2]) < .5) | keep & at('HeroStone') & (t[:, :, 2].min(1) < 10) & (t[:, :, 2].max(1) > 10) & (c[:, 1] < Y0 - .95) & (c[:, 1] > Y0 - 1.8); x = np.unique(np.round(c[q & (c[:, 1] < Y0 - .95), 0] - mx)); say(len(x) >= 6, f'columns before the front near {x.tolist()} m from the middle')
    n = (keep & at('HeroPane') & (c[:, 0] > COURT[0] - 1) & (c[:, 0] < COURT[1] + 1) & (c[:, 1] > COURT[2] - 1) & (c[:, 1] < COURT[3] + 1)).sum()//2; say(n > 120, f'{n} windows on the court'); low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3.3, f'goes down to {low:.2f} m'); say(31 < P[:, 2].max() < 34, f'top of the middle roof {P[:, 2].max():.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'walls' in LINES else {}, EYES, ((X0, Y0, .1), (X1, 32., 26.)), solid=('HeroStone', 'HeroStep', 'HeroRoof', 'HeroWood'), more=more, hull_slack=1.3)
