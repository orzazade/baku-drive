"""Is WorldBusinessCenter.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WorldBusinessCenter.glb [hit=<dir>/WorldBusinessCenterHit.glb] [measure=1] [own=1] [spoil=round balconies|waves of the south wall|windows|railings|glass of the round storey|green dome|violet top of the shaft|glass shop at the street|awning]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'wall and balconies': (70.0, 70.4), 'block on the roof': (76.1, 76.5), 'violet shaft': (80.2, 80.5)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-117., -183., 1.7), (44., -62., 1.7), (37., -113., 1.7), (34., 20., 1.7), (24., 60., 1.7), (-60., 40., 1.7), (26., 0., 1.7), (90., -100., 120.), (-70., 90., 60.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('round balconies', 'HeroStone', (-16.6, -16, 11.5), (17, 16.5, 70.3), 3000),
    ('waves of the south wall', 'HeroStone', (-9, -16, 11), (9, -13.3, 70.4), 700),
    ('windows', 'Glazing', (-14, -15.5, 13), (14, 13.2, 69), 600),
    ('railings', 'HeroPaint', (-16.6, -16, 13), (17, 16.5, 70.4), 600),
    ('glass of the round storey', 'Glazing', (-7.6, -6.7, 74), (7.6, 8.5, 77), 100),
    ('green dome', 'HeroPaint', (-4.4, -3.5, 79.4), (4.4, 5.3, 82.4), 50),
    ('violet top of the shaft', 'HeroMetal', (-8.7, 13.2, 75.8), (-0.3, 18.2, 80.5), 50),
    ('glass shop at the street', 'Glazing', (17, -13, 0.2), (18, 13, 8.4), 150),
    ('awning', 'HeroMetal', (13.7, -13.3, 8.4), (18.7, 13.5, 11.1), 150)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-17., -17., -4.), (20., 19., 86.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
