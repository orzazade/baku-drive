"""Is SquareRow.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SquareRow.glb [hit=<dir>/SquareRowHit.glb] [measure=1] [own=1] [spoil=windows|balconies|cornice|bands|shops|roof|back|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import W, D, F1, F2, F3, EAVE, TOP, RIDGE, BALC, SPAN
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'windows': (9., 11.), 'cornice': (15.4, 16.3)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(60, 1.6, 24) + check.ring(75, 45., 12, .2) + [(x, -14., 1.6) for x in (-30., -18., -6., 6., 18., 30.)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    g, gl, stone, iron = at('Glazing'), at('Glass'), at('HeroStone'), at('HeroPaint'); f = (n1 < -.9) & (y < -D + .4)
    if bad == 'windows': keep &= ~(g & f & (z > F2) & (z < F3) & (x > 25.))
    if bad == 'balconies': keep &= ~(iron & (y < -D - .4) & (z > F3) & (x > 0))
    if bad == 'cornice': keep &= ~(stone & (z > EAVE + .2) & (y < -D - .3))
    if bad == 'bands': keep &= ~(stone & (y < -D - .12) & (z > F2 - .7) & (z < F2 - .02))
    if bad == 'shops': keep &= ~(gl & f)
    if bad == 'roof': keep &= ~(at('HeroRoof') & (n1 < -.1))
    if bad == 'back': keep &= ~(g & (n1 > .9) & (y > D - .5) & (z > F3))
    a = [len(np.unique(np.round((x[keep & g & f & (z > p) & (z < q)] + W - .6)/SPAN - .5))) for p, q in ((F1, F2 - .5), (F2, F3 - .5), (F3, EAVE))]; say(min(a) == 26, f'windows in the front, {a[0]}, {a[1]} and {a[2]} on the three floors (26 each)')
    n = [float(np.ptp(x[k])) if (k := keep & iron & (y < -D - .4) & (z > p) & (z < p + 1.)).any() else 0. for p in (F1, F2, F3)]; v = [int((keep & stone & (y < -D - .7) & (z > p - .2) & (z < p + .02)).sum()) for p in (F1, F2, F3)]; m = [int((keep & iron & (y < -D - .9) & (z > p) & (z < p + 1.)).sum())/sum(k for _, k in BALC[p]) for p in (F1, F2, F3)]; say(min(m) > 100, f'iron rails of the balconies, at least {min(m):.0f} triangles a window'); say(min(n) > 50., f'balconies along the whole front, over at least {min(n):.0f} m')
    c = float(size[keep & stone & (z > EAVE + .2) & (y < -D - .3)].sum()); say(c > 105., f'white cornice on small blocks, {c:.0f} m2'); b = float(size[keep & stone & (y < -D - .12) & (z > F2 - .7) & (z < F2 - .02)].sum()); say(b > 25., f'white band under the third row, {b:.0f} m2')
    s = float(size[keep & gl & f].sum()); say(s > 15., f'glass of the shops and doors, {s:.0f} m2'); r = [float(size[keep & at('HeroRoof') & k].sum()) for k in (n1 < -.1, n1 > .1)]; say(min(r) > 380., f'tin roof with two long sides, at least {min(r):.0f} m2'); q = len(np.unique(np.round((x[keep & g & (n1 > .9) & (y > D - .5) & (z > F3)] + W - .6)/SPAN - .5))); say(q == 26, f'{q} windows in the top floor at the back')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'windows' in LINES else {}, EYES, ((-34.6, -8.2, .1), (34.6, 8., 19.6)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
