"""Is SportsHall.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SportsHall.glb [hit=<dir>/SportsHallHit.glb] [measure=1] [own=1] [spoil=windows on the avenue|windows to the boulevard|six-sided windows|sloping piers|net on the band|south piers|terrace|tower|porch]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'windows': (8.4, 9.0), 'band': (15.5, 16.1), 'top of the band': (18.0, 18.6)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(66., -41., 1.7), (11., -42., 1.7), (-44., -54., 1.7), (0., -36., 1.7), (-70., -30., 1.7), (-60., 40., 1.7), (0., 60., 1.7), (60., 60., 1.7), (75., 0., 1.7), (-120., -110., 80.), (120., 110., 80.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('windows on the avenue', 'Glazing', (-38, -26, 6), (42, -25, 13), 150),
    ('windows to the boulevard', 'Glazing', (-38, 25, 6), (31, 26, 13), 100),
    ('six-sided windows', 'Glazing', (-38, -24.5, 2), (42, -22.9, 4), 26),
    ('sloping piers', 'HeroStone', (-38, -27.1, 4), (43, -25, 13), 480),
    ('net on the band', 'HeroPaint', (-46, -28.3, 12.7), (46, -26, 18.8), 80),
    ('south piers', 'HeroStone', (41, -24, -3.5), (46, 24, 13), 90),
    ('terrace', 'HeroStep', (-39, -29, -3.5), (43, -23, 2), 20),
    ('tower', 'HeroStone', (36, 26.8, -4), (46, 37, 20.8), 200),
    ('porch', 'HeroStone', (-42.5, -26, 3.5), (-37, -4, 10.5), 20)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-47., -29.5, -4.), (47., 38., 22.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
