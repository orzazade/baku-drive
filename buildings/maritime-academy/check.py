"""Is MaritimeAcademy.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MaritimeAcademy.glb [hit=<dir>/MaritimeAcademyHit.glb] [measure=1] [own=1] [spoil=round windows of the front|round windows of the street side|ground windows|upper windows|letters|balconies|columns|parapet|metal roof|back windows]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'ground': (1.45, 1.55), 'second': (7.29, 7.31), 'upper': (17.6, 17.72), 'parapet': (21.75, 21.85)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-34., -52., 1.7), (8., -48., 1.7), (30., -50., 1.7), (-50., 0., 1.7), (-60., 30., 1.7), (50., 50., 40.), (-30., -60., 30.), (13., -55., 25.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('round windows of the front', 'Glazing', (-17.3, -25.8, 6), (20.2, -25.2, 15.6), 50),
    ('round windows of the street side', 'Glazing', (-20.5, -25.8, 6), (-15.8, 22.6, 15.6), 60),
    ('ground windows', 'Glazing', (-17.3, -25.8, 0), (20.2, -25.2, 4.3), 60),
    ('upper windows', 'Glazing', (-17.3, -25.8, 17.5), (20.2, -25.2, 19.6), 15),
    ('letters', 'HeroPaint', (-6, -26.9, 16.7), (7, -26.5, 17.8), 4),
    ('balconies', 'HeroPaint', (-16.5, -27.4, 6), (20.3, -26.2, 13.4), 15),
    ('columns', 'HeroStone', (14.5, -26.6, 6.1), (20.2, -26.1, 16.9), 25),
    ('parapet', 'HeroStone', (-17.8, -26.4, 20.3), (20.5, -25, 22.1), 80),
    ('metal roof', 'HeroRoof', (-20.6, -26, 20.5), (20.5, 26, 24), 1500),
    ('back windows', 'Glazing', (17, -26, 1), (20.5, 26, 20), 100)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-23., -28., -4.), (22., 28., 26.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
