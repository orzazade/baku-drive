"""Is WinterParkHouse.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WinterParkHouse.glb [hit=<dir>/WinterParkHouseHit.glb] [measure=1] [own=1] [spoil=giant arches of the long house|giant arch in the middle|bow windows|columns of the walk|long house dome|turrets|turret domes|great dome|shop windows|window grilles|zinc roof|steps]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'long house and tower': (17.0, 17.6), 'tower': (35.0, 35.5), 'square block': (45.6, 46.4)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(69., -43., 1.7), (64., -19., 1.7), (-122., -103., 1.7), (20., -13., 1.7), (-10., -46., 1.7), (-70., -20., 1.7), (80., 20., 1.7), (20., 60., 1.7), (120., -130., 90.), (20., 95., 60.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('giant arches of the long house', 'Glazing', (-59, -0.2, 5), (38, 0.5, 28), 800),
    ('giant arch in the middle', 'Glazing', (-13, -0.4, 28.6), (-8, 0, 33.6), 10),
    ('bow windows', 'HeroStone', (-30, -1.8, 14.5), (9, -0.5, 29), 90),
    ('columns of the walk', 'HeroStone', (-59, -0.7, 0.3), (38, 0.9, 4.2), 150),
    ('long house dome', 'HeroPaint', (-20, 2, 33), (-2, 20, 43), 330),
    ('turrets', 'HeroStone', (40.5, 3.6, 11), (46.4, 12, 45.2), 240),
    ('turret domes', 'HeroPaint', (40, 3, 45), (61, 40, 51.4), 110),
    ('great dome', 'HeroPaint', (43.5, 14, 48), (57.5, 28, 62), 230),
    ('shop windows', 'Glazing', (42, 4.8, 1.8), (59, 5.3, 9.1), 40),
    ('window grilles', 'HeroPaint', (42, 4.4, 11), (59, 4.6, 40), 9),
    ('zinc roof', 'HeroRoof', (-60, -0.1, 30), (39, 20, 32.5), 500),
    ('steps', 'HeroStep', (46, 2.9, -3.3), (55, 4.8, 1.9), 15)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-61., -4., -4.), (62., 39., 62.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
