"""Is ReliefWall<n>.glb good enough for the game? The checks are in kit/check.py, what only this wall needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ReliefWall3.glb [hit=<dir>/ReliefWall3Hit.glb] [measure=1] [own=1] [spoil=flat|flags|short]
spoil breaks the wall in memory (no slope, no reliefs, one panel missing); then the check has to fail. lines.json holds the outer lines."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from places import P as PLACES, ONE, GRADE
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]; NAME = os.path.basename(path)[:-4]; p = PLACES[NAME]; L = p['panels']*ONE
HEIGHTS = {'all heights': (-1e9, 1e9), 'low wall': (-2., .4), 'plates': (2.4, 1e9)}; f = os.path.join(here, 'lines.json'); LINES = json.load(open(f)).get(NAME, {}) if os.path.exists(f) else {}
EYES = [(x, -y, z) for y, z in ((6, 1.6), (14, 1.6), (30, 6.)) for x in np.linspace(-L/2 - 12, L/2 + 12, 12)] + [(x, 14., 2.5) for x in np.linspace(-L/2 - 8, L/2 + 8, 8)]


def more(say, P, F, M, names, N):
    P = P[np.unique(F)].copy(); bad = OPT.get('spoil'); P[:, 2] -= GRADE*P[:, 0]*(0 if bad == 'flat' else 1)
    if bad == 'short': P = P[P[:, 0] < L/2 - ONE]
    for i in range(p['panels']):
        a = -L/2 + i*ONE; q = P[(P[:, 0] > a + .02) & (P[:, 0] < a + ONE - .02) & (P[:, 1] > .43)]; hi = lambda u, v: q[(q[:, 0] > a + u) & (q[:, 0] < a + v), 2].max() if ((q[:, 0] > a + u) & (q[:, 0] < a + v)).any() else 0.
        say(abs(hi(3.6, 8.4) - 4.97) < .06 and abs(hi(.1, 3.5) - 4.32) < .06, f'panel {i + 1}: low plate {hi(.1, 3.5):.2f} m, tall plate {hi(3.6, 8.4):.2f} m over the pavement')
        r = q[(q[:, 2] > 1.5) & (q[:, 2] < 4.)]; y = np.unique(r[:, 1].round(3)); n = 0 if bad == 'flags' else len(r); say(n > 2500, f'panel {i + 1}: {n} corners of the reliefs')
    say(P[:, 2].min() < -2.5, f'goes down to {P[:, 2].min():.2f} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), g.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(g) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or LINES else {}, EYES, ((-L/2, -.1, .05), (L/2, 1., 4.8)), solid=('HeroPaint', 'HeroStone', 'HeroStep'), more=more, hull_slack=.15)
