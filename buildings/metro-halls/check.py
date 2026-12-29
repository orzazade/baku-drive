"""Are the halls of the metro good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <name.glb> hit=<nameHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, halls
from check import ring
name = next(os.path.basename(a)[:-4] for a in sys.argv[sys.argv.index('--') + 1:] if a.endswith('.glb') and '=' not in a)
# Left, right, front, back: what stands on the ground, and all of it with the roof.
LINES = {'MayMetro': ([-30.66, 29.95, -1.83, 36.74], [-40.52, 33.02, -8.17, 42.87]), 'XetaiMetro': ([-15.26, 15.96, -.7, 31.03], [-16.4, 19.2, -4.9, 32.2]), 'NizamiMetro': ([-11.21, 11.21, -5.1, 14.], [-11.31, 11.37, -5.22, 14.]), 'MayPorch': ([-3.42, 3.42, -1.52, 0.], [-3.52, 3.52, -1.65, 0.])}[name]
TOP = {'MayMetro': 15.3, 'XetaiMetro': 12.4, 'NizamiMetro': 9.6, 'MayPorch': 4.5}[name]; FAR = {'MayMetro': 70, 'XetaiMetro': 50, 'NizamiMetro': 40, 'MayPorch': 16}[name]


def more(say, P, F, M, names, N):
    say(abs(P[:, 2].max() - TOP) < .2, f'top at {P[:, 2].max():.2f} m'); say(P[:, 2].min() < -.75, f'goes down to {P[:, 2].min():.2f} m')
    mid, hall = P[F].mean(1), M == names.index('Hall')
    for x, y, z, turn in halls.GATES[name]:          # behind every door one sees the lit hall, at the height of its floor, less than a metre in
        d = mid[hall] - (x, y, z); q = d[(abs(d[:, 0]) < 2.8) & (abs(d[:, 1]) < 1.)] if turn == 0 else d[(abs(d[:, 1]) < 2.8) & (abs(d[:, 0]) < 1.)]; say(len(q) >= 2 and q[:, 2].min() > 0, f'a door with the hall behind it at {x:.1f} {y:.1f} {z:.2f}')


if __name__ == '__main__':
    x = (LINES[1][0] + LINES[1][1])/2; y = (LINES[1][2] + LINES[1][3])/2; seen = [(x + a, y + b, z) for a, b, z in ring(FAR, 1.6, 24, .1) + ring(FAR*1.3, 12., 16, .2) + ring(FAR, 40., 12, 0.)]
    if name == 'MayPorch': seen = [q for q in seen if q[1] < -2.]          # its back is the wall of the house
    L = LINES; check.main({'on the ground': L[0], 'all heights': L[1]}, {'on the ground': (-1e9, .5), 'all heights': (-1e9, 1e9)}, seen, ((L[1][0], L[1][2], .1), (L[1][1], L[1][3], TOP)), solid=('Marble', 'HeroStone', 'HeroStep', 'HeroRoof') + (('HeroPaint',) if name != 'MayMetro' else ()), more=more, hull_slack=1.)
