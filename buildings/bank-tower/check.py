"""Is BankTower.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BankTower.glb [hit=<dir>/BankTowerHit.glb] [measure=1] [own=1] [spoil=glass|bands|shops|word|roof|steps|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, BLUE, HIGH, N as FLOORS, ROOF
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.4, -.5), 'glass': (10., 44.), 'back edge': (59.6, 59.9)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(56, 1.6, 24, 0., 3., 0.) + check.ring(100, 60., 12, .2, 3., 0.) + [(x, -22., 1.6) for x in (-8., 2., 12.)] + [(26., -6., 1.6), (10., -14.6, 2.5)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; f = (y < -5.) & (N[:, 1] < -.3)
    if bad == 'glass': keep &= ~(at('Glazing') & (z > 30.) & (z < 33.))
    if bad == 'bands': keep &= ~(at('HeroPaint') & (z > BLUE[0]) & (z < BLUE[1]))
    if bad == 'shops': keep &= ~at('Glass')
    if bad == 'word': keep &= ~(at('Lamp') & (z > 6.))
    if bad == 'roof': keep &= ~(at('HeroPaint') & (z > ROOF) & (z < ROOF + .08))
    if bad == 'steps': keep &= ~(at('HeroStep') & (z > .5))
    g = [float(size[keep & at('Glazing') & f & (z > BLUE[1] + k*HIGH) & (z < BLUE[1] + (k + 1)*HIGH)].sum()) for k in range(FLOORS)]; say(min(g) > 90., f'glass to the crossing on {sum(v > 90 for v in g)} of {FLOORS} floors, {min(g):.0f} m2 or more each')
    a = float(size[keep & at('HeroPaint') & f & (z > BLUE[0]) & (z < BLUE[1])].sum()); say(a > 15., f'blue band of {a:.0f} m2'); a = float(size[keep & at('Glass') & f].sum()); say(a > 80., f'shop glass of {a:.0f} m2'); say(int((keep & at('Lamp') & (z > 6.)).sum()) > 60, 'the lit word is there')
    a = float(size[keep & at('HeroPaint') & (N[:, 2] > .9) & (z > ROOF) & (z < ROOF + .08)].sum()); say(a > 60., f'glass roof over the terrace of {a:.0f} m2'); e = [round(float(v), 2) for v in np.unique(np.round(z[keep & at('HeroStep') & (N[:, 2] > .9)], 2))]; say(len(e) == 5, f'five steps: {e}')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3.1, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'glass' in LINES else {}, EYES, ((-16.3, -15.8, .1), (20., 16.3, 58.)), solid=('HeroStone', 'HeroPaint'), more=more, hull_slack=2.)
