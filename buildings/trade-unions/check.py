"""Is TradeUnions.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TradeUnions.glb [hit=<dir>/TradeUnionsHit.glb] [measure=1] [own=1] [spoil=shop windows|small windows|tall windows|attic windows|windows to the west|windows to the east|pillars|doorway|cornice|lamps|yard windows]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'ground': (1.55, 1.75), 'first': (8.6, 8.75), 'third': (17.35, 17.5), 'attic': (22.85, 23.0)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(-30., -45., 1.7), (0., -40., 1.7), (38., -37., 1.7), (55., 0., 1.7), (-55., 0., 1.7), (0., 60., 30.), (-40., 50., 30.), (20., -60., 30.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('shop windows', 'Glazing', (-30.4, -15.2, 0.3), (30.4, -14.8, 4), 80),
    ('small windows', 'Glazing', (-30.4, -15.2, 4.8), (30.4, -14.8, 6.4), 24),
    ('tall windows', 'Glazing', (-30.4, -15.2, 8.5), (30.4, -14.8, 20.3), 78),
    ('attic windows', 'Glazing', (-30.4, -15.2, 22.8), (30.4, -14.8, 25.3), 26),
    ('windows to the west', 'Glazing', (29.8, -15, 0.3), (30.4, 14.6, 25.3), 80),
    ('windows to the east', 'Glazing', (-30.5, -15, 0.3), (-29.9, 14.3, 25.3), 80),
    ('pillars', 'HeroStone', (-30.4, -15.5, 7.8), (30.4, -15.3, 21.3), 150),
    ('doorway', 'HeroStone', (-3.2, -16.8, 0), (2.8, -15.9, 8.3), 45),
    ('cornice', 'HeroStone', (-31.5, -16.3, 21.2), (31.5, -15.5, 22.5), 12),
    ('lamps', 'Lamp', (-30.5, -15.9, 6.6), (30.5, -15.5, 8.1), 0.3),
    ('yard windows', 'Glazing', (-14, -2.0, 1), (15, -1.2, 25.2), 50)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-34., -20., -4.), (34., 18., 31.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
