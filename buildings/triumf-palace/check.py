"""Is TriumfPalace.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TriumfPalace.glb [hit=<dir>/TriumfPalaceHit.glb] [measure=1] [own=1] [spoil=turrets|floors|arches|foot]
spoil breaks the house in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, tower as w
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'podium': (-3.5, 9.), 'floors': (11., 60.), 'turrets': (62., 71.)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'}
EYES = check.ring(34, 1.6, 20) + check.ring(60, 1.6, 20, .1) + check.ring(75, 45., 12, .2) + check.ring(80, 90., 8, .1)


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); keep = np.ones(len(F), bool)
    if bad == 'turrets': keep &= c[:, 2] < w.TOP + 1.
    if bad == 'floors': keep &= ~(at('HeroPane') & (c[:, 2] > 25) & (c[:, 2] < 30))
    if bad == 'arches': keep &= ~(at('HeroGlass') & (c[:, 2] > w.Z3) & (np.abs(c[:, 0]) < 12))
    f = [int((keep & at('HeroPane') & (N[:, 1] < -.9) & (c[:, 2] > z) & (c[:, 2] < z + w.F)).sum())//2 for z in w.floors()]; say(f == [8]*3 + [12]*8 + [8]*4, f'windows of the front on each of the 15 floors of flats: {f}')
    a = [int((keep & at('HeroGlass') & (N[:, 1] < -.9) & (c[:, 2] > w.Z3 + .5) & (c[:, 1] > -w.HY - .1) & (np.abs(c[:, 0] - x) < 2.2)).sum()) for x in (-6.6, 6.6)]; say(min(a) > 40, f'glass of the two tall arches: {a} triangles')
    q = t[keep].reshape(-1, 3); h = [round(float(q[(q[:, 0]*x > 10) & (q[:, 1]*y > 8), 2].max()), 2) for x in (-1, 1) for y in (-1, 1)]; say(min(h) > 69., f'points of the four turrets at {h} m'); low = q[:, 2].min() if bad != 'foot' else 0.; say(low < -3.3, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or 'floors' in LINES else {}, EYES, ((-16., -13.2, .1), (16., 13.2, 68.)), solid=('HeroStone', 'HeroStep', 'HeroRoof', 'HeroPaint', 'HeroGlass'), more=more, hull_slack=.5)
