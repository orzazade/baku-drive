"""Is InterContinental.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/InterContinental.glb [hit=<dir>/InterContinentalHit.glb] [measure=1] [own=1] [spoil=stone walls|windows|carving and frames|green roof|half-round windows|name and lamps|balconies and canopy]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'main cornice': (32.3, 32.6), 'top of the round gables': (38.9, 39.6)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(20., -25., 1.7), (-20., -25., 1.7), (0., -14., 1.7), (0., -1., 1.7), (50., 10., 1.7), (-50., 10., 1.7), (0., 60., 1.7), (60., -60., 60.), (-60., 70., 70.), (0., 12., 60.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('stone walls', 'HeroStone', (-29, -2, -4.1), (29, 37, 41), 7000),
    ('windows', 'HeroPane', (-29, -1, 0), (29, 37, 36), 700),
    ('carving and frames', 'HeroPaint', (-29, -2, 0), (29, 37, 39), 700),
    ('green roof', 'HeroRoof', (-27, 2, 32.3), (27, 35, 39), 1100),
    ('half-round windows', 'Glazing', (-24, 1.4, 33), (24, 1.6, 37), 40),
    ('name and lamps', 'Lamp', (-29, -2, 0), (29, 37, 33), 20),
    ('balconies and canopy', 'HeroMetal', (-9, 1.5, 3.4), (9, 18, 31), 60)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -1.5, f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-30., -2., -5.), (30., 38., 41.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
