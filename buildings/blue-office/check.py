"""Is BlueOffice.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BlueOffice.glb [hit=<dir>/BlueOfficeHit.glb] [measure=1] [own=1] [spoil=glass|open|topwindows|grooves|shops|edge|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import EAVE, HIGH, N as FLOORS, Z as FLOOR, YF, YB, XE, OUT, TOP, BASE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'floors': (12., 46.), 'roof edge': (54.1, 54.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(56, 1.6, 24) + check.ring(110, 74., 12, .2) + [(x, -24., 1.6) for x in (-14., 0., 14.)] + [(26., -14., 1.6), (27., 4., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    front = (y < YF + .7) & (n1 < -.5); g = lambda f: keep & at('Glazing') & front & (y > YF - .02) & (z > f) & (z < f + HIGH)
    if bad == 'glass': keep &= ~(at('Glazing') & front & (z > 27.8) & (z < 30.7))
    if bad == 'open': keep &= ~(at('Glazing') & (y < YF - .1) & (z > BASE))
    if bad == 'topwindows': keep &= ~(at('Glazing') & front & (z > EAVE - HIGH) & (x > 5.))
    if bad == 'grooves': keep &= ~(at('HeroPaint') & (x > 13.) & (x < 14.4) & (y < YF + 1.) & (z > BASE + .5) & (z < 49.))
    if bad == 'shops': keep &= ~at('Glass')
    if bad == 'edge': keep &= ~(at('HeroStone') & (z > EAVE + .3) & (y < YF - .3))
    a = [float(size[g(f)].sum()) for f in FLOOR[:-1]]; say(min(a) > 60., f'blue glass on each of {FLOORS - 1} floors, at least {min(a):.0f} m2'); k = int((keep & at('Glazing') & (y < YF - .1) & (z > BASE)).sum()); say(k > 200, f'panes pushed open ({k} triangles)')
    w = [float(size[keep & at('Glazing') & front & (z > EAVE - HIGH) & (np.abs(x + 12.75*(1 - (2*i + 1)/8)) < 1.5)].sum()) for i in range(8)]; say(min(w) > 3., f'eight windows under the edge, at least {min(w):.1f} m2 each')
    r = [int((keep & at('HeroPaint') & (np.abs(x - v) < .6) & (y < YF + .5) & (z > BASE + .5) & (z < 49.)).sum()) for v in (-13.7, 13.7)]; say(min(r) > 800, f'dark grooves with slats at both ends, at least {min(r)} triangles')
    s = float(size[keep & at('Glass') & (n1 < -.9)].sum()); say(s > 45., f'glass of the shops, {s:.0f} m2'); e = float(size[keep & at('HeroStone') & (z > EAVE + .3) & (y < YF - .3)].sum()); say(e > 40., f'the slanting edge of the roof, {e:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-17.8, -13.3, .1), (17.8, 9.4, 57.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
