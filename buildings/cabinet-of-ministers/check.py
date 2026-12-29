"""Is CabinetMinisters.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CabinetMinisters.glb [hit=<dir>/CabinetMinistersHit.glb] [measure=1] [own=1] [spoil=main door|tall glass of the main block|gallery of the main block|round loggias|windows south|windows of the corner wing|gate|tower arcade|balustrade|red roofs|arches|back windows]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (1.0, 1.05), 'fifth': (14.0, 14.05), 'block': (22.0, 22.05)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-22., -42., 1.6), (0., -30., 1.7), (-75., -30., -1.), (-150., 15., -1.), (55., -204., 56.), (70., 60., 40.), (-60., 80., 40.), (75., -20., 3.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('main door', 'HeroPaint', (-2.2, -0.5, -0.1), (2.2, -0.2, 4), 12),
    ('tall glass of the main block', 'Glazing', (-12, -0.7, 13), (12, 0, 19.2), 55),
    ('gallery of the main block', 'HeroStone', (-8, -1, 20.8), (8, -0.3, 23.3), 15),
    ('round loggias', 'HeroStone', (-49, -1, 5.2), (-31.7, 4, 19.9), 150),
    ('windows south', 'Glazing', (13.4, 0.1, 5), (51, 0.4, 20), 70),
    ('windows of the corner wing', 'Glazing', (-31.6, 0.1, 5), (-13.4, 0.4, 20), 45),
    ('gate', 'HeroPaint', (-85, 28, -7.5), (-70, 45, 5.7), 70),
    ('tower arcade', 'HeroStone', (-124, 48, 25), (-106, 74, 29.4), 180),
    ('balustrade', 'HeroStone', (-124, 48, 30), (-106, 74, 31), 60),
    ('red roofs', 'HeroRoof', (-124, -3, 19.9), (53, 74, 33), 3000),
    ('arches', 'HeroStone', (-31.6, -0.1, 2), (51, -0.06, 4.4), 8),
    ('back windows', 'Glazing', (-32, 14, -1), (32, 16.5, 20), 250)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-125., -3., -5.), (53., 72., 33.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
