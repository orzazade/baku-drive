"""Is MensGymnasium.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MensGymnasium.glb [hit=<dir>/MensGymnasiumHit.glb] [measure=1] [own=1] [spoil=tall windows behind the columns|windows of the rough block|doors and round lights|windows of the west side|windows of the stairs|windows of the right wing|years 1911 1912|columns|small posts|gable|frames]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'rough stone': (1.0, 1.6), 'second row': (9.0, 9.6), 'columns': (15.0, 15.6), 'roof edge': (21.9, 22.4)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-15., -58., 1.7), (-60., -56., 1.7), (-62., 0., 1.7), (-58., 40., 1.7), (30., -58., 1.7), (60., -40., 1.7), (70., 70., 60.), (-80., -80., 60.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('tall windows behind the columns', 'Glazing', (-29, -30.7, 12), (-1, -30.4, 20.2), 45),
    ('windows of the rough block', 'Glazing', (-30, -31.7, 2), (0.3, -31.5, 10.3), 50),
    ('doors and round lights', 'Glazing', (-19, -32.0, 0.2), (-11, -31.8, 5.4), 14),
    ('windows of the west side', 'Glazing', (-39.1, -30, 2), (-38.9, 31, 19.2), 250),
    ('windows of the stairs', 'Glazing', (-39.4, -13, 1.6), (-39.1, -7, 19.4), 20),
    ('windows of the right wing', 'Glazing', (1, -30.05, 2), (39.2, -29.8, 19.2), 120),
    ('years 1911 1912', 'HeroPaint', (-37, -30.4, 12.8), (-33, -30.2, 13.4), 0.05),
    ('columns', 'HeroStone', (-29.6, -32.0, 13), (-0.1, -31.1, 19.5), 90),
    ('small posts', 'HeroStone', (-28, -31.8, 11.1), (-1.8, -31.3, 12.3), 25),
    ('gable', 'HeroStone', (-21, -33, 23.2), (-9, -31.6, 26.8), 15),
    ('frames', 'HeroPaint', (-39.3, -31.3, 2), (39.3, 31, 20.2), 60)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-45., -38., -4.), (45., 37., 28.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
