"""Is GrandHayat<n>.glb good enough for the game? The checks are in kit/check.py, what only these towers need is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GrandHayat3.glb [hit=<dir>/GrandHayat3Hit.glb] [measure=1] [own=1] [spoil=twist|low|foot|hall]
spoil breaks the tower in memory (a block turned the wrong way, one block missing, no foot, no hall); then the check has to fail. lines.json holds the outer lines of the finished models."""
import sys, os, json
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from places import P as PLACES
import tower as t
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]; NAME = os.path.basename(path)[:-4]; HALL = PLACES[NAME]['hall']
HEIGHTS = {'all heights': (-1e9, 1e9), 'base': (-3.3, 12.), **{f'block {i + 1}': (t.Z0 + 15.5*i + 2, t.Z0 + 15.5*i + 12) for i in range(5)}}; f = os.path.join(here, 'lines.json'); LINES = json.load(open(f)).get(NAME, {}) if os.path.exists(f) else {}
EYES = check.ring(60, 1.6, 20, 0., -20. if HALL else 0., 0.) + check.ring(95, 1.6, 20, .15) + check.ring(110, 60., 12, .3) + check.ring(100, 120., 8, .1)


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); P = P[np.unique(F)].copy()
    if bad == 'low': P = P[(P[:, 2] < 60) | (P[:, 2] > 75)]; P[:, 2] -= np.where(P[:, 2] > 75, 15.5, 0)
    if bad == 'foot': P[:, 2] = np.maximum(P[:, 2], 0)
    if bad == 'hall': P = P[P[:, 0] > -18.3]
    for i in range(5):
        z = t.Z0 + i*t.RISE; a = -t.ANGLE if i % 2 == 0 else t.ANGLE; a = -a if bad == 'twist' and i == 2 else a; q = P[(P[:, 0] > -18.3) & (P[:, 2] > (16. if HALL and i == 0 else z - .01)) & (P[:, 2] < z + 12.)]
        far = [max((q[:, :2] @ np.array([cos(g), sin(g)])).max() if len(q) else 0, 0) for g in (a + np.arange(4)*np.pi/2)]; say(len(q) > 0 and max(abs(v - t.H) for v in far) < .01, f'block {i + 1} is a square of {2*t.H} m turned {-np.degrees(a):+.1f} degrees with the clock: {[round(float(v), 2) for v in far]} from its middle')
    say(abs(P[P[:, 2] < 90, 2].max() - 0 - t.TOP) < 5 and P[:, 2].max() > t.TOP and abs(P[(np.abs(P[:, 0]) > 14) & (P[:, 2] > 60), 2].max() - t.TOP) < .02, f'edge of the last block at {P[(np.abs(P[:, 0]) > 14), 2].max():.2f} m ({t.TOP:.2f}), roof houses up to {P[:, 2].max():.2f} m'); say(P[:, 2].min() < -3.4, f'goes down to {P[:, 2].min():.2f} m')
    if HALL: q = P[(P[:, 0] < -30) & (P[:, 2] > 5.)]; say(len(q) > 0 and abs(q[:, 0].min() + 61.3) < .1, f'the hall reaches {-q[:, 0].min() if len(q) else 0:.1f} m to the south-east')


if __name__ == '__main__':
    x0, x1 = (-62, 17) if HALL else (-17, 17)
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), g.append(ok)), P, F, M, names, None); sys.stdout.flush(); sys.exit(0 if all(g) else 1)
    check.main(LINES, HEIGHTS if 'measure' in OPT or LINES else {}, EYES, ((x0, -17, .05), (x1, 17, 92.)), solid=('HeroPaint', 'HeroStone', 'HeroGlass', 'HeroSteel'), more=more, hull_slack=1.9)
