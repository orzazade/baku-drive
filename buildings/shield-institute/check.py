"""Is ShieldInstitute.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ShieldInstitute.glb [hit=<dir>/ShieldInstituteHit.glb] [measure=1] [own=1] [spoil=shields|glass|stair|blade|slits|slats|mast|hall|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import south, LS, F as FL, N as LEVELS, EAVE, DRUM, RD
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'halls': (.6, 3.2), 'floors': (4., 35.), 'roof edge': (35.2, 36.1), 'end walls': (37., 38.6)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(75, 1.6, 24) + check.ring(100, 60., 12, .2) + [(x, -24., 1.6) for x in (-24., -12., 0., 12., 24.)] + [(-46., y, 1.6) for y in (-4., 8.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone, metal, g = at('HeroStone'), at('HeroMetal'), at('Glazing'); K = np.array([south(u) for u in np.linspace(0, LS, 1500)]); inside = y - np.interp(x, K[:, 0], K[:, 1]); out = -inside; e, w = x > 34.5, x < -30.
    if bad == 'shields': keep &= ~(stone & (out > .45) & (x > 0) & (x < 32.) & (z > 20.) & (z < 34.5))
    if bad == 'glass': keep &= ~(g & (np.abs(inside) < .8) & (x > -3.) & (z > 20.))
    if bad == 'stair': keep &= ~(stone & (t[..., 2].max(1) > EAVE + .1) & (y < -8.))
    if bad == 'blade': keep &= ~(stone & (t[..., 2].max(1) > EAVE + .1) & (x > 32.))
    if bad == 'slits': keep &= ~(g & (x < -32.5))
    if bad == 'slats': keep &= ~(stone & (inside > 9.) & (np.abs(n1) < .6) & (z > 12.) & (z < 34.))
    if bad == 'mast': keep &= ~metal
    if bad == 'hall': keep &= ~(g & (np.hypot(x - DRUM[0], y - DRUM[1]) < RD) & (y > DRUM[1] + 3))
    Z = [(FL*i + .3, FL*i + 3.4) for i in range(1, LEVELS)]; m = keep & stone & (out > .45) & (n1 < -.6) & (x > 0) & (x < 32.); s = [float(size[m & (z > a) & (z < c)].sum()) for a, c in Z]; say(min(s) > 25., f'cast shields on {len(s)} floors of the bent front, at least {min(s):.0f} m2 each'); q = [float(size[keep & g & (np.abs(inside) < .8) & (n1 < -.6) & (x > -3.) & (z > a) & (z < c)].sum()) for a, c in Z]; say(min(q) > 80., f'dark windows behind them, at least {min(q):.0f} m2 on a floor')
    top = lambda k: float(P[F[keep & stone & k]][..., 2].max()); v = [top(k) for k in ((y < -8.) & (x < -3.), (x > 32.) & (z > 30.), w & (z > 30.), (x > 5.) & (x < 13.) & (y < -4.))]; say(min(v[:3]) > v[3] + 2.4, f'stair block {v[0]:.1f}, end walls {v[1]:.1f} and {v[2]:.1f}, front {v[3]:.1f} m')
    r = int((keep & g & (x < -32.5)).sum()); say(r >= 200, f'one row of narrow windows in the west wall ({r} triangles)'); a = float(size[keep & stone & (inside > 9.) & (np.abs(n1) < .6) & (z > 12.) & (z < 34.)].sum()); say(a > 400., f'upright slats at the back, {a:.0f} m2'); b = int((keep & metal & (z > EAVE)).sum()); say(b > 300, f'the mast ({b} triangles)'); h = float(size[keep & g & (np.hypot(x - DRUM[0], y - DRUM[1]) < RD) & (y > DRUM[1] + 3)].sum()); say(h > 50., f'glass of the round hall, {h:.0f} m2')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof edge' in LINES else {}, EYES, ((-39.6, -15.2, .1), (39.6, 15.9, 43.6)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
