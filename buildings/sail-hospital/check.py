"""Is SailHospital.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SailHospital.glb [hit=<dir>/SailHospitalHit.glb] [measure=1] [own=1] [spoil=front|blade|slats|bands|wings|boxes|door|wall|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import X0, X1, Y1, BASE, FLOOR, ROWS, APEX, FALL, HT, YH, EAVE, TOP, OUT, DOOR, LIFT, lean, roof
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'wings': (12., 15.), 'tower': (30., 45.)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(120, 1.6, 24, .9) + check.ring(150, 90., 12, .2) + [(x, -66., 1.6) for x in (-80., -60., -40., -20., 0., 14.)] + [(28., y, 1.6) for y in (-10., 40., 90.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone = at('Glazing'), at('Glass'), at('HeroStone'); d = y - lean(z); fr = (d > -.2) & (d < 1.7) & (x > X0) & (x < X1) & (n1 < -.5); lvl = lambda k: (z > BASE + FLOOR*k) & (z < BASE + FLOOR*(k + 1))
    if bad == 'front': keep &= ~(g & fr & (z > 40.) & (z < 44.))
    if bad == 'blade': keep &= ~(stone & (x > X1) & (x < X1 + .5) & (d > 0.) & (d < 2.8) & (z > 30.) & (z < 50.))
    if bad == 'slats': keep &= ~(stone & (x > X1 - .7) & (x < X1 + .5) & (y > YH) & (z > HT + 1.3))
    if bad == 'bands': keep &= ~(stone & (x > 14.) & (z > 9.) & (z < 12.5))
    if bad == 'wings': keep &= ~(g & (z < EAVE) & (x < X0 - 1.))
    if bad == 'boxes': keep &= ~(stone & (y < -39.2) & (x > -36.) & (x < -26.) & (z > 9.))
    if bad == 'door': keep &= ~gl
    if bad == 'wall': keep &= ~(stone & (y < -60.) & (x < -70.))
    a = [float(size[keep & g & fr & lvl(k)].sum()) for k in range(ROWS - 1)]; say(min(a) > 12., f'eighteen rows of windows in the leaning front, at least {min(a):.0f} m2 each'); top = P[F[stone & fr]][..., 2].max(); say(abs(top - APEX) < .1, f'the front ends at {top:.1f} m'); q = [float(size[keep & stone & (x*1. > X1) & (x < X1 + .5) & (d > 0.) & (d < 2.8) & (z > e) & (z < e + 10.)].sum()) for e in (0., 10., 20., 30., 40., 50.)]; say(min(q) > 25., f'leaning edge on the long side, at least {min(q):.0f} m2 every ten metres')
    v = float(size[keep & stone & (n0 > .9) & (x > X1 - .7) & (x < X1 + .5) & (y > YH) & (z > HT + 1.3)].sum()); say(v > 230., f'slats and edge under the falling roof, {v:.0f} m2'); b = [float(size[keep & stone & (x > 14.) & (n0 > .5) & (z > BASE + FLOOR*k + 2.5) & (z < BASE + FLOOR*k + 4.7)].sum()) for k in range(4)]; say(min(b) > 200., f'white bands along the long wing, at least {min(b):.0f} m2 each')
    w = [float(size[keep & g & k & lvl(j)].sum()) for k in (x < X0 - 1., x > X1 + 1.) for j in range(4)]; say(min(w) > 180., f'blue strips in both wings, at least {min(w):.0f} m2 a floor'); e = float(size[keep & stone & (y < -39.2) & (x > -36.) & (x < -26.) & (z > 9.)].sum()); say(e > 7., f'glass box in the front with its frame, {e:.0f} m2')
    o = float(size[keep & gl].sum()); say(o > 60., f'tall glass of the entrance, {o:.0f} m2'); y1 = min(float(size[keep & stone & (y < -60.) & (n1 < -.9) & k].sum()) for k in (x < -68., x > -68.)); say(y1 > 90., f'stone wall on the avenue, at least {y1:.0f} m2 in each half')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'wings' in LINES else {}, EYES, ((-93., -62.5, .1), (19.5, 114.2, 71.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
