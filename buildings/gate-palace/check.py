"""Is GatePalace.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GatePalace.glb [hit=<dir>/GatePalaceHit.glb] [measure=1] [own=1] [spoil=windows|shops|arches|loggias|rails|corner|pilasters|cornice|vault|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from house import F2, F3, F as ROWS, WALL, TALL, EAVE, X0, X1, Y0, Y1, LEFT, RIGHT, P as PC, MID, GATE, ARCH, PARTS
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.1, -.6), 'halls': (.8, 3.5), 'floors': (8.5, 27.), 'roof edge': (28.4, 28.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(95, 1.6, 24) + check.ring(110, 60., 12, .2) + [(x, -36., 1.6) for x in (-40., -20., 0., 20., 40.)] + [(MID, -27., 1.6), (MID, 4., 1.6)]


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T; n0, n1, n2 = N.T
    stone = at('HeroStone'); U = [X0 + (i + .5)*PC for i in range(26)]; K = [q for q, n, _ in PARTS for _ in range(n)]; G = [i for i in range(26) if i not in (12, 13)]; L = [U[i] for i in range(26) if K[i] == 'L']; front = y < Y0 + 1.3
    if bad == 'windows': keep &= ~(at('Glazing') & front & (np.abs(x - U[9]) < 1.) & (z > ROWS[2]) & (z < ROWS[3]))
    if bad == 'shops': keep &= ~(at('Glass') & (np.abs(x - U[20]) < 1.4))
    if bad == 'arches': keep &= ~(at('Glazing') & front & (np.abs(x - U[4]) < 1.2) & (z > F2) & (z < F3))
    if bad == 'loggias': keep &= ~(at('Glazing') & (np.abs(x - L[1]) < 1.) & (z > ROWS[1]) & (z < ROWS[2]))
    if bad == 'rails': keep &= ~(stone & (np.abs(x - L[2]) < 1.3) & (y < Y0 + .6) & (z > ROWS[1] + .1) & (z < ROWS[1] + .9))
    if bad == 'corner': keep &= ~(at('Glazing') & (x > X1 + 1.) & (y < RIGHT[2] + .5) & (y > RIGHT[2]) & (z > ROWS[2]))
    if bad == 'pilasters': keep &= ~(stone & (y < Y0 - .15) & (z > ROWS[4] + .2) & (z < TALL - .4))
    if bad == 'cornice': keep &= ~(stone & (y < Y0 - .3) & (z > TALL - .1))
    if bad == 'vault': keep &= ~(stone & (np.abs(x - MID) < GATE/2 - .05) & (y > Y0 + 1.) & (y < Y1 - 1.) & (z > 4.) & (z < ARCH + .1))
    g = [int((keep & at('Glazing') & front & (np.abs(x - U[i]) < 1.) & (z > f) & (z < f + 3.2)).sum()) for i in range(26) if K[i] != 'L' for f in ROWS[:6]]; say(min(g) >= 6, f'{len(g)} windows on the front, at least {min(g)} triangles each'); s = [float(size[keep & at('Glass') & (np.abs(x - U[i]) < 1.4) & (n1 < -.9)].sum()) for i in G]; say(min(s) > 7., f'{len(s)} shop windows, at least {min(s):.1f} m2 each')
    a = [int((keep & at('Glazing') & front & (np.abs(x - U[i]) < 1.2) & (z > F2) & (z < F3)).sum()) for i in G]; say(min(a) >= 6, f'{len(a)} round arched windows over the shops, at least {min(a)} triangles each'); l = [int((keep & at('Glazing') & (np.abs(x - v) < 1.) & (y > Y0 + 1.5) & (y < Y0 + 2.5) & (z > f) & (z < f + 3.)).sum()) for v in L for f in ROWS[:4]]; say(min(l) >= 6, f'{len(l)} open loggias with a door behind, at least {min(l)} triangles each'); r = [int((keep & stone & (np.abs(x - v) < 1.3) & (y < Y0 + .6) & (z > f + .1) & (z < f + .9)).sum()) for v in L for f in ROWS[:4]]; say(min(r) > 200, f'stone rails before them, at least {min(r)} triangles each')
    c = [float(size[keep & at('Glazing') & (x*v > w + 1.) & (y < e + .5) & (y > e) & (n1 < -.9)].sum()) for v, w, e in ((-1, -X0, LEFT[2]), (1, X1, RIGHT[2]))]; say(min(c) > 35., f'glass of the two corner bays, {min(c):.0f} m2 and more'); q = float(size[keep & stone & (y < Y0 - .15) & (z > ROWS[4] + .2) & (z < TALL - .4) & (n1 < -.9)].sum()); say(q > 45., f'pilasters of the middle part, {q:.0f} m2'); k = float(size[keep & stone & (y < Y0 - .3) & (z > TALL - .1)].sum()); say(k > 80., f'cornice of the middle part, {k:.0f} m2')
    v = float(size[keep & stone & (np.abs(x - MID) < GATE/2 - .05) & (y > Y0 + 1.) & (y < Y1 - 1.) & (z > 4.) & (z < ARCH + .1)].sum()); say(v > 90., f'the round vault of the gate, {v:.0f} m2'); free = int(((np.abs(x - MID) < GATE/2 - .1) & (z > -.1) & (z < 4.6)).sum()); say(free == 0, f'nothing stands in the gate ({free} triangles)')
    low = P[:, 2].min() if bad != 'foot' else 0; say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'halls' in LINES else {}, EYES, ((-54.2, -22.6, .1), (54., 22.6, 32.8)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.)
