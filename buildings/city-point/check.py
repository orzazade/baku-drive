"""Is CityPoint.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CityPoint.glb [hit=<dir>/CityPointHit.glb] [measure=1] [own=1] [spoil=green squares and drums|stone frames|windows|glass box|drum windows|letters CITY POINT|orange louvres|round pavilion|terrace]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'frames of the long sides': (22.5, 38.4), 'glass box': (44.7, 45.1), 'top of the orange tower': (49.2, 49.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-47., -55., 0.), (92., -31., 2.), (-8., -92., 1.7), (-34., -2., 1.7), (-60., 20., 1.7), (40., 10., 1.7), (10., 70., 1.7), (-85., -100., 95.), (60., 85., 60.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('green squares and drums', 'HeroPaint', (-14.6, -31, 2), (14.6, 33, 50), 1500),
    ('stone frames', 'HeroStone', (-13.4, -31, 2), (13.4, 33, 30), 900),
    ('windows', 'Glazing', (-13, -30, 0), (13, 33, 45), 2200),
    ('glass box', 'Glazing', (-12.1, -11.4, 25), (12.1, 28.4, 45), 1200),
    ('drum windows', 'Glazing', (-14.6, -26, 26.5), (-3.5, -14.2, 45.7), 110),
    ('letters CITY POINT', 'HeroPaint', (-11.9, -11.4, 45), (-11.2, 2.0, 46.9), 3),
    ('orange louvres', 'HeroPaint', (-10, -10, 46.5), (10, 23, 48.2), 200),
    ('round pavilion', 'HeroPaint', (-17.8, 16.4, -4), (-8.8, 25.4, 10.3), 100),
    ('terrace', 'HeroStep', (-17.5, -33, -4.1), (14.3, 33.3, 0), 400)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-20., -36., -5.), (16., 35., 52.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
