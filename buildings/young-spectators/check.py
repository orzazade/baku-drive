"""Is YoungSpectators.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/YoungSpectators.glb [hit=<dir>/YoungSpectatorsHit.glb] [measure=1] [own=1] [spoil=drums and belts|columns|tubes|black glass|mosaic wall|doors|lift tower|truss|stage glass|fins|orange letters|black board|red roof]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'columns': (1.2, 1.35), 'glass': (6.6, 6.8), 'parapet': (16.2, 16.3), 'stage': (25.9, 26.05)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-43., -35., 2.), (4., -40., 1.7), (37., -30., 1.7), (15., -27., 1.7), (-30., -26., 1.7), (60., 40., 40.), (-50., 40., 40.), (0., -50., 45.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('drums and belts', 'HeroMetal', (-19.1, -20.3, 3.6), (27.1, -10.9, 16.5), 500),
    ('columns', 'HeroMetal', (-18, -18.9, 0), (26, -17.5, 3.9), 70),
    ('tubes', 'HeroMetal', (-18, -19.2, 5), (26, -17.4, 13.4), 150),
    ('black glass', 'Glazing', (-18, -19.4, 4.9), (26, -10.9, 13.7), 280),
    ('mosaic wall', 'HeroPaint', (-17.6, -14, 0), (25.2, -13.6, 2.7), 20),
    ('doors', 'Glazing', (-17.6, -14, 0), (25.2, -13.6, 2.7), 20),
    ('lift tower', 'Glazing', (-22.1, -15.8, 0.3), (-18.5, -11.5, 16.8), 90),
    ('truss', 'HeroPaint', (-22.9, -13.9, 0), (-21.7, -12.7, 14.6), 5),
    ('stage glass', 'Glazing', (-13.6, -10, 16), (21.6, 1, 26.1), 500),
    ('fins', 'HeroMetal', (-14.1, -0.4, 16), (22.1, 1.2, 27.3), 20),
    ('orange letters', 'HeroPaint', (25.7, -17, 4.3), (25.9, -10.9, 5.0), 0.5),
    ('black board', 'HeroPaint', (-24.3, -15.6, 1), (-21.8, -14.9, 4.3), 10),
    ('red roof', 'HeroRoof', (-23, -13, 15), (25.5, 15, 18), 500)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-25., -22., -4.), (28., 17., 30.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
