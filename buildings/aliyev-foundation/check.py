"""Is AliyevFoundation.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/AliyevFoundation.glb [hit=<dir>/AliyevFoundationHit.glb] [measure=1] [own=1] [spoil=lattice north|lattice east|silver dome|drum|windows north|windows east|ground windows north|columns of the north door|doors|iron baskets|back windows|metal roof]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (1.0, 1.05), 'fourth': (18.6, 18.7), 'roof': (33.4, 33.5)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-51.7, -53., 1.6), (-5., -36., 1.7), (-48., 2., 1.7), (30., -50., 4.), (60., 60., 45.), (-60., 40., 20.), (-45., -45., 55.), (30., 0., 10.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('lattice north', 'HeroStone', (-7.5, -23.4, 14), (-2.5, -22.9, 31.2), 30),
    ('lattice east', 'HeroStone', (-28, -5, 14), (-25, 1, 31.2), 30),
    ('silver dome', 'HeroRoof', (-27, -23, 37), (-16, -12, 44), 90),
    ('drum', 'HeroStone', (-27, -23, 34), (-16, -12, 37.2), 50),
    ('windows north', 'Glazing', (-20, -22, 7), (15, -20, 31), 60),
    ('windows east', 'Glazing', (-27, -14, 7), (-22, 21, 31), 60),
    ('ground windows north', 'Glazing', (-20, -22, 1.9), (15, -20, 5.2), 30),
    ('columns of the north door', 'HeroStone', (-11.5, -24.5, 1.6), (1.5, -22.75, 11.5), 70),
    ('doors', 'HeroPaint', (-7, -21.5, 0.7), (-3, -19, 4.5), 7),
    ('iron baskets', 'HeroPaint', (-27, -24, 7.9), (-16, -11, 9), 1),
    ('back windows', 'Glazing', (-23, 17, 1.9), (13, 21, 31), 80),
    ('metal roof', 'HeroRoof', (-18, -14, 38), (13.5, 21, 41.5), 700)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-26., -24., -3.), (16., 21., 45.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
