"""Is BlueBays.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BlueBays.glb [hit=<dir>/BlueBaysHit.glb] [measure=1] [own=1] [spoil=bays|bars|entrance|portal|shops|tiles|back|screen|roof|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import BAY, XE, XA, XB, XW, YE, YA, YB, BACK, G0, G1, CAP, TOP, EAVE, ROWS
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'shops': (1., 1.05), 'bays': (8.2, 8.3), 'roof': (15.5, 15.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = [(-40., -30., 1.8), (-14., -21., 1.7), (60., -24., 1.8), (48., 46., 34.), (-50., 40., 20.), (10., -30., 1.8), (-16., -20., 1.8), (0., 50., 5.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone, metal = at('Glazing'), at('Glass'), at('HeroStone'), at('HeroMetal'); fr = n1 < .3
    if bad == 'bays': keep &= ~(g & (abs(x - BAY[2][0]) < 2.6) & (y < YB + .1))
    if bad == 'bars': keep &= ~(metal & (y < YA) & (z > G0) & (z < G1) & (abs(x - BAY[0][0]) < 4.2))
    if bad == 'entrance': keep &= ~(g & (x < XA) & (y < YE + .2) & (z > 9.) & (z < 12.))
    if bad == 'portal': keep &= ~(stone & (x < XA - .2) & (y < YE - 1.) & (z < 3.6))
    if bad == 'shops': keep &= ~(gl & (x > 16.))
    if bad == 'tiles': keep &= ~(stone & (x > XW - .05) & (y > 2.))
    if bad == 'back': keep &= ~(g & (y > BACK - .4) & (z > 7.) & (z < 9.5))
    if bad == 'screen': keep &= ~(stone & (z > EAVE + .12) & (y < YE + 1.))
    if bad == 'roof': keep &= ~(at('HeroRoof') & (z > EAVE - .8) & (x > 5.))
    a = [float(size[keep & g & fr & (abs(x - m) < w + .1) & (y < v + .1) & (z > G0 + (G1 - G0)/ROWS*k) & (z < G0 + (G1 - G0)/ROWS*(k + 1))].sum()) for m, w, o, v in BAY for k in range(ROWS)]; say(min(a) > 11., f'five round bays with five rows of blue glass, at least {min(a):.0f} m2 a row'); r = [float(size[keep & metal & (abs(x - m) < w + .3) & (y < v + .1) & (z > G0) & (z < G1)].sum()) for m, w, o, v in BAY]; say(min(r) > 20., f'light bars before the glass, at least {min(r):.0f} m2 in each bay')
    e = [float(size[keep & g & (x < XA) & (y < YE + .2) & (z > k) & (z < k + 2.)].sum()) for k in (3.7, 5.7, 7.7, 9.7, 11.6)]; say(min(e) > 20., f'wide curved wall of glass over the entrance, at least {min(e):.0f} m2 every two metres'); p = float(size[keep & stone & (x < XA - .2) & (y < YE - 1.) & (z < 3.6) & (n1 < -.9)].sum()); say(p > 25., f'dark portal, {p:.0f} m2 to the street')
    v = [float(size[keep & gl & (x > XB) & k].sum()) for k in (x < 16.4, x > 16.4)]; say(min(v) > 30., f'glass of the shops, at least {min(v):.0f} m2 in each half'); w = [float(size[keep & stone & (n0 > .9) & (x > XW - .05) & k].sum()) for k in (y < 2., y > 2.)]; say(min(w) > 180., f'tiles of the west end, at least {min(w):.0f} m2 in each half'); q = [float(size[keep & g & (n1 > .9) & (y > BACK - .4) & (z > k) & (z < k + 1.4)].sum()) for k in (.85, 4.15, 7.45, 10.75)]; say(min(q) > 20., f'four rows of windows at the back, at least {min(q):.0f} m2')
    d = float(size[keep & stone & (z > EAVE + .12) & (y < YE + 1.) & (n1 < -.5)].sum()); say(d > 9., f'white arched screen over the entrance, {d:.0f} m2'); h = [float(size[keep & at('HeroRoof') & (n2 > .9) & (z > EAVE - .8) & k].sum()) for k in (x < 1.5, x > 1.5)]; say(min(h) > 400., f'flat roof, at least {min(h):.0f} m2 in each part')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof' in LINES else {}, EYES, ((-24., -13., -5.), (32., 15., 19.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
