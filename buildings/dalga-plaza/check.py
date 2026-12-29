"""Is DalgaPlaza.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/DalgaPlaza.glb [hit=<dir>/DalgaPlazaHit.glb] [measure=1] [own=1] [spoil=glass of the front|glass of the back|windows in the towers|giant columns|red columns|balconies|arched roof|frames in the glass|steps]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'glass front': (15.0, 15.6), 'second step': (32.0, 32.6), 'third step': (39.0, 39.6)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(74., -19., 1.7), (12., -22., 1.7), (-60., -30., 1.7), (0., -30., 1.7), (30., -14., 1.7), (50., 30., 1.7), (0., 50., 1.7), (-50., 20., 1.7), (190., -360., 98.), (-120., 110., 90.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('glass of the front', 'Glazing', (-25, -8.5, 5), (25, -5, 46), 900),
    ('glass of the back', 'Glazing', (-25, 8, 5), (25, 8.6, 46), 1400),
    ('windows in the towers', 'Glazing', (-27, -3, 6), (27, 2, 43), 55),
    ('giant columns', 'HeroStone', (-20, -11.3, 6.3), (20, -8.6, 21.8), 380),
    ('red columns', 'HeroPaint', (-20, -7, 36), (20, -5.5, 41.6), 45),
    ('balconies', 'HeroStone', (24, 1.5, 4.5), (26.3, 4.4, 41), 80),
    ('arched roof', 'HeroStone', (-20, -7.3, 41.2), (20, 8.8, 46), 400),
    ('frames in the glass', 'HeroStone', (-24, -8.3, 5), (24, -6.8, 14.5), 90),
    ('steps', 'HeroStep', (-8, -11.5, -3.3), (8, -6, 1.2), 25)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-27., -14., -4.), (27., 9.2, 47.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
