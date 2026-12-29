"""Is NizamiMall.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/NizamiMall.glb [hit=<dir>/NizamiMallHit.glb] [measure=1] [own=1] [spoil=windows of the long front|windows of the slanting front|windows of the nose|gold corner|windows of the dark bays|shop windows|round balconies|giant columns|dome|terrace|gable]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'shops': (3.0, 3.6), 'balconies': (20.5, 21.1), 'edge of the front': (57.2, 57.8), 'nose': (66.0, 66.6)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(70., -40., 1.7), (62., 0., 1.7), (62., 38., 3.), (20., 75., 3.), (-28., 120., 3.), (-80., 70., 3.), (60., -90., 1.7), (0., -110., 1.7), (120., 60., 90.), (-90., -90., 90.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('windows of the long front', 'Glazing', (24, -22, 13), (40, 18, 58), 250),
    ('windows of the slanting front', 'Glazing', (2, 12, 13), (28, 42, 58), 200),
    ('windows of the nose', 'Glazing', (-42, 38, 13), (6, 58, 72), 500),
    ('gold corner', 'Glazing', (34, -50, 5), (43.5, -40, 49), 400),
    ('windows of the dark bays', 'Glazing', (33, -41, 14), (42, -20, 52), 120),
    ('shop windows', 'Glazing', (24, -22, 1.9), (44, 18, 11.4), 150),
    ('round balconies', 'HeroStone', (26, -14, 12), (38, 16, 58), 1500),
    ('giant columns', 'HeroPaint', (-33, 52, 1), (-28, 58, 60), 300),
    ('dome', 'HeroRoof', (26, -50, 55), (42, -34, 59), 150),
    ('terrace', 'HeroStep', (30, -52, -1), (50, 8, 2), 250),
    ('gable', 'HeroStone', (-46, 36, 72.3), (-28, 54, 77), 40)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-47., -61., -4.), (52., 65., 78.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
