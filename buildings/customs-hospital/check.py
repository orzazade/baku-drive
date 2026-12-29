"""Is CustomsHospital.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CustomsHospital.glb [hit=<dir>/CustomsHospitalHit.glb] [measure=1] [own=1] [spoil=stone walls|pale bands and columns|slots of the front|golden letters|round windows|glass front and big window|lights|stairs and plinth]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'band with the name': (11.2, 11.5), 'edge of the roof': (39.0, 39.3)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(26., -18., 1.7), (18., -19., 1.7), (-30., -20., 1.7), (0., -14., 1.7), (45., 15., 1.7), (-45., 15., 1.7), (0., 60., 1.7), (40., 55., 40.), (60., -70., 80.), (-60., 70., 80.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('stone walls', 'HeroStone', (-21, -7, -4.1), (21, 38, 42), 5000),
    ('pale bands and columns', 'HeroPaint', (-22, -7, -4.1), (23, 39, 42), 1500),
    ('slots of the front', 'Glazing', (-19, 0.4, 14), (19, 1.7, 33), 25),
    ('golden letters', 'HeroPaint', (-10, -6.5, 9.8), (11.2, -3.5, 11.1), 6),
    ('round windows', 'Glazing', (-9.5, -4.6, 7), (10, -2.8, 8.7), 6),
    ('glass front and big window', 'Glazing', (-13, -5, 1), (19, 1.5, 9), 100),
    ('lights', 'Lamp', (-20, -7, 5.9), (21, 1.5, 33), 8),
    ('stairs and plinth', 'HeroStep', (-11, -7.2, -4.1), (21, 28, 1.4), 60)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-22., -9., -5.), (23., 39., 44.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
