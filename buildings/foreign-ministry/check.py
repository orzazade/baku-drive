"""Is ForeignMinistry.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ForeignMinistry.glb [hit=<dir>/ForeignMinistryHit.glb] [measure=1] [own=1] [spoil=windows of the long side|windows of the street ends|windows to the court|windows in the bays|doors and porch windows|columns|gable|roof windows|roofs|round gable|fence|frames]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'ground floor': (1.0, 1.6), 'third row': (9.0, 9.6), 'round windows': (12.0, 12.6), 'edge of the roof': (19.6, 20.2)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-62., -60., 1.7), (-58., -10., 1.7), (0., -70., 1.7), (60., -50., 1.7), (-60., 30., 1.7), (58., 10., 1.7), (80., 80., 70.), (-90., -90., 70.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('windows of the long side', 'Glazing', (-39.8, -34, 1), (-39.4, 34, 17.2), 150),
    ('windows of the street ends', 'Glazing', (-38, -35, 1), (38, -34.8, 17.2), 25),
    ('windows to the court', 'Glazing', (-24.9, -20, 1), (-24.3, 0, 17.2), 40),
    ('windows in the bays', 'Glazing', (-24.6, -34, 1), (-24.3, -22, 17.2), 20),
    ('doors and porch windows', 'Glazing', (-8.5, -2.3, 0.6), (5, -2.1, 10), 18),
    ('columns', 'HeroStone', (-10.4, -5.4, 1), (6.4, -3.9, 10), 50),
    ('gable', 'HeroStone', (-11, -6.2, 20.6), (7, -5.0, 24), 15),
    ('roof windows', 'Glazing', (-40.2, -35.4, 20.8), (40.2, 20, 22.6), 12),
    ('roofs', 'HeroRoof', (-41, -36, 20.3), (41, 36, 26.5), 2200),
    ('round gable', 'HeroStone', (-39.8, -4, 23.6), (-39, 3.5, 26), 6),
    ('fence', 'HeroPaint', (-24, -35.2, 0.4), (24, -34.8, 2.3), 2.5),
    ('frames', 'HeroPaint', (-40, -35.2, 0.9), (40, 1, 17.2), 60)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-46., -42., -4.), (46., 41., 28.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
