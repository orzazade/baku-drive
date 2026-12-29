"""Is RadissonBaku.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RadissonBaku.glb [hit=<dir>/RadissonBakuHit.glb] [measure=1] [own=1] [spoil=stone walls|glass|frames, joints and dark reveals|canopy and rails|names|granite foot|roofs|hedges]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'roof plate': (35.2, 36.6), 'low hall': (12.0, 12.4)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(20., -25., .7), (-20., -25., .7), (43., -14., .7), (52., -8., .7), (-50., 10., 1.7), (-23., -9., .7), (-55., 30., 1.7), (0., 60., 1.7), (70., 30., 1.7), (60., -60., 60.), (-60., 80., 70.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('stone walls', 'HeroStone', (-36, -2, -8.1), (66, 37, 37), 5500),
    ('glass', 'Glazing', (-35, -2, -1), (66, 37, 36), 1100),
    ('frames, joints and dark reveals', 'HeroPaint', (-36, -4, -8.1), (66, 37, 37), 700),
    ('canopy and rails', 'HeroMetal', (-36, -4, 0), (66, 37, 39), 120),
    ('names', 'Lamp', (-36, -3, 1), (66, 10, 34), 10),
    ('granite foot', 'HeroStep', (-36, -4, -8.1), (66, 19, 3), 150),
    ('roofs', 'HeroRoof', (-35, -1, 11), (51, 36, 37), 1000),
    ('hedges', 'HeroLeaf', (-36, -2, -1), (66, 19, 1), 25)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-36., -5., -9.), (66., 37., 39.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
