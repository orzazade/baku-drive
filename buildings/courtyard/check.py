"""Is Courtyard.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/Courtyard.glb [hit=<dir>/CourtyardHit.glb] [measure=1] [own=1] [spoil=glass behind the columns|shop windows|windows of the towers|windows of the wings|letters|canopy|clock|round windows|domes|spires|columns|iron rails|dormers]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'shops': (5.6, 5.9), 'first ledge': (10.2, 10.5), 'gallery': (24.0, 24.3), 'attic': (30.6, 31.2)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(0., -60., 1.7), (60., -45., 1.7), (-60., -45., 1.7), (105., 0., 1.7), (-105., -10., 1.7), (0., 60., 1.7), (110., 90., 90.), (-110., -90., 80.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('glass behind the columns', 'Glazing', (-17, -21.6, 0.5), (24, -21, 9.9), 250),
    ('shop windows', 'Glazing', (-83, -23, 0.3), (84, -20.4, 4.8), 80),
    ('windows of the towers', 'Glazing', (65, -22.35, 6), (84, -22.1, 27), 40),
    ('windows of the wings', 'Glazing', (-66, -20.35, 7), (66, -20.1, 23), 150),
    ('letters', 'HeroPaint', (-1.5, -25.1, 4.4), (9, -24.8, 5.9), 1.5),
    ('canopy', 'HeroPaint', (-4, -25.1, 4), (11, -23, 6.3), 40),
    ('clock', 'HeroPaint', (0.5, -22.4, 31.5), (6.2, -21.9, 37), 25),
    ('round windows', 'Glazing', (66, -21.6, 33), (83, -21.2, 39), 12),
    ('domes', 'HeroRoof', (-83, -23, 43), (84, -3, 57), 1200),
    ('spires', 'HeroRoof', (-83, -23, 57), (84, -3, 72), 30),
    ('columns', 'HeroStone', (-18.5, -24.3, 1), (25.5, -22, 7.3), 150),
    ('iron rails', 'HeroPaint', (-66, -21.2, 10.9), (66, -20.4, 12.1), 15),
    ('dormers', 'Glazing', (-66, -20.4, 29.4), (66, -20.1, 32.4), 15)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -1.5, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-90., -32., -4.), (90., 33., 73.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
