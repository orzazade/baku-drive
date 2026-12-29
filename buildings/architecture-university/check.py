"""Is ArchitectureUniversity.glb good enough for the game? The checks are in kit/check.py; PARTS is what only this building needs: a name, the material, where it is and the least area in m2.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArchitectureUniversity.glb [hit=<dir>/ArchitectureUniversityHit.glb] [measure=1] [own=1] [spoil=pale plates and the dark wall|windows of the slab, front|windows of the slab, back|roof fins|stone base|windows of the base|mast]
spoil takes that part away in memory; then the check has to fail."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'base': (8.0, 8.3), 'roof of the slab': (54.9, 55.4), 'roof fins': (58.2, 58.7)}; LINES = {k: v for k, v in json.load(open(os.path.join(here, 'lines.json'))).items() if k != 'box'} if 'measure' not in OPT else {}
EYES = [(85., -81., 1.7), (92., -80., 1.7), (0., -60., 1.7), (-90., -50., 1.7), (-85., 70., 1.7), (90., 70., 1.7), (0., 80., 1.7), (0., -20., 1.7), (90., -120., 110.), (-90., 120., 110.)]
# name, material, lowest and highest (x, y, z), least area
PARTS = [
    ('pale plates and the dark wall', 'HeroPaint', (-53, -1, 9), (53, 19, 56), 15000),
    ('windows of the slab, front', 'Glazing', (-53, -0.1, 10), (53, 1.2, 52), 580),
    ('windows of the slab, back', 'Glazing', (-53, 15, 10), (53, 17.8, 52), 420),
    ('roof fins', 'HeroPaint', (-47, 0, 55.3), (47, 2.6, 58.6), 550),
    ('stone base', 'HeroStone', (-54, -3, -6.1), (72, 19, 6.6), 1500),
    ('windows of the base', 'Glazing', (-54, -3, 0), (66, -1.5, 6.5), 230),
    ('mast', 'HeroMetal', (47, 0.5, 54), (52, 4, 65), 6)
]


def more(say, P, F, M, names, N):
    t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2
    for what, mat, low, high, least in PARTS:
        q = (M == names.index(mat)) & (c >= low).all(1) & (c <= high).all(1) if mat in names else np.zeros(len(F), bool); a = 0. if OPT.get('spoil') == what else float(size[q].sum()); say(a >= least, f'{what}: {a:.1f} m2 (at least {least})')
    low = P[:, 2].min(); say(low < -3., f'goes down to {low:.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-56., -9., -7.), (73., 31., 66.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal'), more=more, hull_slack=2.0)
