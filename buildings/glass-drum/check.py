"""Is GlassDrum.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GlassDrum.glb [hit=<dir>/GlassDrumHit.glb] [measure=1] [own=1] [spoil=glass|bars|rim|shops|entrance|left|right|slabs|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import R, N as PANES, FRONT, BASE, LOW, GLASS, RIM, ROOF, L0, L1, R0, R1, B0, SHOPS, CROSS
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'halls': (.6, 3.3), 'blocks': (5., 12.), 'roof edge': (13.3, 13.65)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(60, 1.6, 24) + check.ring(76, 40., 12, .2) + [(x, -26., 1.6) for x in (-18., -8., 0., 8., 18.)] + [(-27., y, 1.6) for y in (-8., 2.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, metal = at('HeroStone'), at('HeroMetal'); rr = np.hypot(x, y); ring = (rr > R - .3) & (rr < R + .2) & (y < B0)
    if bad == 'glass': keep &= ~(at('Glazing') & ring & (z > 9.4))
    if bad == 'bars': keep &= ~(metal & ring & (y < 0) & (np.abs(n2) < .3))
    if bad == 'rim': keep &= ~(stone & (rr > R + .15) & (z > GLASS + .3))
    if bad == 'shops': keep &= ~(at('Glass') & (np.abs(x - SHOPS[4][0]) < 1.6))
    if bad == 'entrance': keep &= ~(at('Glass') & (y > FRONT + 3.) & (np.abs(x) < CROSS))
    if bad == 'left': keep &= ~(at('Glazing') & (y < FRONT + .5) & (x < L1) & (z > 8.))
    if bad == 'right': keep &= ~(at('Glazing') & (y < FRONT + .5) & (x > R0) & (z < 8.))
    if bad == 'slabs': keep &= ~(stone & (n1 < -.9) & (y < FRONT - .01) & (z < BASE))
    g = [float(size[keep & at('Glazing') & ring & (rr > R - .03) & (y < 0) & (z > a) & (z < c)].sum()) for a, c in ((4.4, 6.5), (6.5, 9.4), (9.4, GLASS))]; say(min(g) > 45., f'curved glass in each floor of the drum, at least {min(g):.0f} m2'); b1 = int((keep & metal & ring & (y < 0) & (np.abs(n2) < .3)).sum()); say(b1 > 400, f'dark bars between the panes ({b1} triangles)'); r = float(size[keep & stone & (rr > R + .15) & (z > GLASS + .3)].sum()); say(r > 120., f'the stepped rim, {r:.0f} m2')
    s = [float(size[keep & at('Glass') & (np.abs(x - m) < w/2) & (n1 < -.9) & (y < FRONT + 1.)].sum()) for m, w in SHOPS]; say(min(s) > 5., f'{len(s)} shop windows, at least {min(s):.1f} m2 each'); e = float(size[keep & at('Glass') & (y > FRONT + 3.) & (np.abs(x) < CROSS) & (n1 < -.9)].sum()); say(e > 25., f'glass of the entrance deep in the dark, {e:.0f} m2'); free = int(((np.abs(x) < CROSS - .9) & (y > FRONT - .6) & (y < FRONT + 3.4) & (z > .15) & (z < 3.3)).sum()); say(free == 0, f'nothing stands before it ({free} triangles)')
    q = [int((keep & at('Glazing') & (y < FRONT + .5) & (x > a) & (x < c) & (z > z0) & (z < z1)).sum()) for a, c in ((L0, L1), (R0, R1)) for z0, z1 in ((5., 8.), (8., 11.5))]; say(min(q) >= 24, f'square windows on both blocks and both floors, at least {min(q)} triangles'); k = float(size[keep & stone & (n1 < -.9) & (y < FRONT - .01) & (z < BASE)].sum()); say(k > 40., f'stone slabs of the foot, {k:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-27.2, -16.4, .1), (27., 28.6, 13.8)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
