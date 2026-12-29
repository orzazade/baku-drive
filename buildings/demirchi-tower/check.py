"""Is DemirchiTower.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/DemirchiTower.glb [hit=<dir>/DemirchiTowerHit.glb] [measure=1] [own=1] [spoil=glass|steel lines and canopy|white rims|pink plate at the top right|canopy|turning door|lights|stone beds and foot]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot of the glass body': (7.98, 8.2), 'edge of the roof': (107.4, 107.8)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(26., -30., 1.7), (0., -22., 1.7), (-30., -26., 1.7), (0., -7., 1.7), (45., 15., 1.7), (-45., 15., 1.7), (0., 60., 1.7), (60., -70., 60.), (-60., 80., 90.), (70., 90., 130.), (0., -90., 50.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('glass', 'Glazing', (-23, -11, -1), (23, 39, 108), 9000),
    ('steel lines and canopy', 'HeroMetal', (-23, -11, -1), (23, 39, 111), 4500),
    ('white rims', 'HeroPaint', (-23, -11, -1), (23, 39, 108.5), 300),
    ('pink plate at the top right', 'Glazing', (21.4, -1, 75), (22.3, 14.5, 108), 250),
    ('canopy', 'HeroMetal', (-5, -7.3, -0.4), (5, -3, 6.4), 68),
    ('turning door', 'Glazing', (-1.9, 0.9, 0), (1.9, 2.75, 2.8), 12),
    ('lights', 'Lamp', (-18, 1, 2), (18, 3, 8.1), 14),
    ('stone beds and foot', 'HeroStep', (-20, -10.4, -4.1), (20, 39, 1), 50)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-24., -12., -5.), (24., 40., 111.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
