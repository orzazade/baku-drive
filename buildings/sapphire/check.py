"""Is Sapphire.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/Sapphire.glb [hit=<dir>/SapphireHit.glb] [measure=1] [own=1] [spoil=blue glass of the front|blue glass of the west front|glass to the south|glass to the north|restaurant glass|letters|balconies|cornice|roof canopy|gable]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'ground': (0.9, 1.7), 'shops': (5.0, 5.2), 'first': (9.2, 9.4), 'belt': (38.0, 38.4)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(60., -30., 1.7), (75., -2., 1.7), (20., -50., 1.7), (-20., -50., 1.7), (-60., -20., 1.7), (0., 50., 1.7), (55., 50., 60.), (-50., -60., 60.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('blue glass of the front', 'Glazing', (34.5, -13, 9.2), (36.4, 9, 46.1), 200),
    ('blue glass of the west front', 'Glazing', (-36.6, -14, 9.2), (-34, 9, 46.1), 200),
    ('glass to the south', 'Glazing', (-35, -14.5, 9.2), (35, -10.5, 46.1), 500),
    ('glass to the north', 'Glazing', (-35, 8, 9.2), (35, 9.8, 46.1), 500),
    ('restaurant glass', 'Glazing', (34, -13, 0.3), (36.4, 9, 7.8), 60),
    ('letters', 'HeroPaint', (34.8, -11.5, 4.2), (36.6, 2, 7.7), 3),
    ('balconies', 'HeroStone', (36.2, -11, 11), (36.8, 1, 36.2), 50),
    ('cornice', 'HeroStone', (36.5, -14.5, 46.2), (38, 7, 47.8), 10),
    ('roof canopy', 'HeroRoof', (5, 4, 48.5), (38, 11, 49.2), 40),
    ('gable', 'HeroStone', (-9, -11.4, 42.4), (9, -10.5, 45), 10)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-40., -18., -4.), (40., 14., 57.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
