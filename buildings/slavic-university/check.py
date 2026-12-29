"""Is SlavicUniversity.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SlavicUniversity.glb [hit=<dir>/SlavicUniversityHit.glb] [measure=1] [own=1] [spoil=stone walls|windows|the mosaic|red porch, frames and name|roof edge|bars and plaques]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'top of the wing': (19.0, 19.5), 'top of the block': (21.2, 21.4)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(27., -30., 1.7), (0., -20., 1.7), (-30., -20., 1.7), (60., -10., 1.7), (55., 30., 1.7), (27., -6., 1.5), (-2., 28., 1.7), (-55., 20., 1.7), (60., -60., 60.), (-60., 80., 70.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('stone walls', 'HeroStone', (-38, -1, -6.1), (38, 45, 22), 9000),
    ('windows', 'HeroPane', (-38, -1, 0), (38, 45, 21), 400),
    ('the mosaic', 'HeroPoster', (17, -0.2, 5.5), (37, 0.2, 13), 2),
    ('red porch, frames and name', 'HeroPaint', (-38, -1, -6.1), (38, 45, 22), 4500),
    ('roof edge', 'HeroRoof', (-38, -1, 19), (38, 45, 22), 30),
    ('bars and plaques', 'HeroMetal', (-38, -1, 0), (38, 45, 20), 28)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-40., -2., -7.), (40., 46., 23.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
