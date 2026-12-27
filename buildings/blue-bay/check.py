"""Is BlueBay.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BlueBay.glb [hit=<dir>/BlueBayHit.glb] [measure=1] [own=1] [spoil=slats|curl|panes|wave|belt|doors|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import XE, XW, YF, YB, PANE, BAND, FLAT, BAY0, BAY1
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.5), 'halls': (1., 4.), 'floors': (4.6, 11.), 'roof edge': (14.5, 14.88)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(44, 1.6, 24) + check.ring(70, 38., 12, .2) + [(x, -30., 1.6) for x in (-12., 0., 12.)] + [(0., -21., 1.6), (8., -21., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    s0 = XE; lam = at('HeroMetal') & (x > s0 + BAY0 + 1.1) & (x < s0 + BAY1 - 1.1) & (y < YF - .3)
    if bad == 'slats': keep &= ~(lam & (z > 6.) & (z < 8.))
    if bad == 'curl': keep &= ~((z > 17.2) & (x > s0 + BAY0) & (x < s0 + BAY1))
    if bad == 'panes': keep &= ~(at('Glazing') & (x > s0 + BAY1) & (y < YF + .5) & (z < PANE))
    if bad == 'wave': keep &= ~(at('HeroPaint') & (z > 15.5) & (y < YF - .4) & (x < 0))
    if bad == 'belt': keep &= ~(at('HeroPaint') & (z > BAND - .01) & (z < FLAT + .01) & (y < YF - .5) & (x > 5.))
    if bad == 'doors': keep &= ~(at('Glass') & (x > s0 + BAY0) & (x < s0 + BAY1))
    a = [int((keep & lam & (z > v) & (z < v + 1.)).sum()) for v in range(4, 17)]; say(min(a) > 30, f'blue slats all the way up the bay, at least {min(a)} triangles a metre'); c = float(size[keep & at('HeroMetal') & (z > 17.2) & (x > s0 + BAY0) & (x < s0 + BAY1)].sum()); say(c > 20., f'the bay rises over the roof, {c:.0f} m2')
    g = [float(size[keep & at('Glazing') & (x > u) & (x < v) & (y < YF + .5) & (z < PANE) & (n1 < -.9)].sum()) for u, v in ((s0, s0 + BAY0), (s0 + BAY1, XW))]; say(min(g) > 50., f'a high pane on each side, {min(g):.0f} m2 or more')
    w = [float(size[keep & at('HeroPaint') & (z > 15.5) & (y < YF - .4) & (s*(x - .5) > 4.9)].sum()) for s in (-1, 1)]; say(min(w) > 3., f'the wavy white edge on both sides, {min(w):.1f} m2 or more'); e = [float(size[keep & at('HeroPaint') & (z > BAND - .01) & (z < FLAT + .01) & (y < YF - .5) & (n1 < -.9) & (s*(x - .5) > 4.9)].sum()) for s in (-1, 1)]; say(min(e) > 8., f'the blue belt, {min(e):.1f} m2 or more')
    d = float(size[keep & at('Glass') & (x > s0 + BAY0) & (x < s0 + BAY1) & (n1 < -.9)].sum()); say(d > 15., f'glass of the doors, {d:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-14.6, -17.8, .1), (14.6, 15.6, 18.7)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
