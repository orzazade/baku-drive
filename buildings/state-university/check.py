"""Are the houses of Baku State University good enough for the game? The checks are in kit/check.py, the numbers of these three houses here. The name of the file says which house.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <BakuStateUniversity.glb> hit=<BakuStateUniversityHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
NAME = os.path.basename([a for a in sys.argv[sys.argv.index('--') + 1:] if a.endswith('.glb') and '=' not in a][0])[:-4]
LINES = json.load(open(os.path.join(here, 'lines.json'))).get(NAME, {}) if os.path.exists(os.path.join(here, 'lines.json')) else {}
near = lambda say, what, got, want, off=.06: say(abs(got - want) < off, f'{what} {got:.2f} m; wanted {want:.2f}')


def main_house(say, P, F, M, names, N):
    at = lambda *b: P[np.all([(P[:, i] > lo) & (P[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]
    say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m')
    near(say, 'top of the attic', at((-30, 30), (-37, -34.7), (20, 30))[:, 2].max(), S.TOP + .05); near(say, 'top of the porch', at((-9, 9), (-44, -36), (6, 7.5))[:, 2].max(), S.PORCH['z1']); near(say, 'front edge of the porch', at((-9, 9), (-46, -40), (5, 7))[:, 1].min(), S.PORCH['y1'] - .17, .12)
    for i in range(S.BAYS + 1): x = S.XC + S.PITCH*(i - S.BAYS/2); q = at((x - .8, x + .8), (S.FRONT - .02, S.FRONT + .02), (8.5, 10.5)); (abs(np.ptp(q[:, 0]) - S.FIN) < .05 if 0 < i < S.BAYS else True) or say(False, f'fin {i} is {np.ptp(q[:, 0]):.2f} m wide')


def north(say, P, F, M, names, N):
    at = lambda *b: P[np.all([(P[:, i] > lo) & (P[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]
    say(P[:, 2].min() <= S.NORTHEAST - 2.99, f'foot at {P[:, 2].min():.2f} m: 3 m under the lowest ground at the north-east corner')
    near(say, 'roof edge of the block along the way', at((52.2, 52.5), (-60, 0), (34, 36.9))[:, 2].max(), S.B1TOP, .12); near(say, 'roof edge of the block across', at((-30, 30), (7.4, 7.7), (36, 37.8))[:, 2].max(), S.B2TOP, .12)


def south(say, P, F, M, names, N):
    at = lambda *b: P[np.all([(P[:, i] > lo) & (P[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]
    say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m'); near(say, 'roof edge', at((-40, 40), (-8.4, -7.95), (36, 39))[:, 2].max(), S.B3TOP, .12)


ring = check.ring
WHICH = {
    'BakuStateUniversity': (main_house, ring(150, 1.6) + ring(125, 1.6, shift=.13, y=-10) + ring(170, 70., 12, .2) + [(x, -58. + abs(x)*.05, 1.6) for x in range(-100, 104, 12)] + [(40., y, 1.6) for y in (0., 14., 28.)] + [(-40., y, 1.6) for y in (0., 14., 28.)] + [(-8., -48., 1.6), (10., -48., 1.6)], ((-104., -43., .3), (105., 35., 22.)),
        {'all heights': (-1e9, 1e9), 'foot, .3 to 1.0 m': (.3, 1.), 'third row, 7 to 8.5 m': (7., 8.5), 'high wall, 19 to 21 m': (19., 21.), 'attic, over 22.5 m': (22.5, 1e9)}),
    'BakuStateUniversity2': (north, ring(120, 1.6, y=-20) + ring(95, 1.6, shift=.13, y=-20) + ring(150, 75., 12, .2, y=-20) + [(x, 26., 3.6) for x in range(-40, 44, 9)] + [(66., y, 1.6) for y in range(-76, 20, 9)] + [(20., y, 1.6) for y in range(-70, -14, 9)], ((-37., -71., .3), (52., 13., 38.)),
        {'all heights': (-1e9, 1e9), 'foot, .3 to 1.0 m': (.3, 1.), 'fifth row, 19 to 20.5 m': (19., 20.5), 'roof edge, 36.2 to 36.6 m': (36.2, 36.6), 'high roof, over 37.2 m': (37.2, 1e9)}),
    'BakuStateUniversity3': (south, ring(110, 1.6) + ring(80, 1.6, shift=.13) + ring(140, 75., 12, .2) + [(x, -26., 1.6) for x in range(-45, 50, 9)] + [(x, 34., 1.6) for x in range(-45, 50, 9)], ((-43., -16., .3), (43., 24., 38.)),
        {'all heights': (-1e9, 1e9), 'foot, .3 to 1.0 m': (.3, 1.), 'fifth row, 19 to 20.5 m': (19., 20.5), 'roof edge, 37.5 to 38 m': (37.5, 38.)}),
}
if __name__ == '__main__': own, eyes, box, heights = WHICH[NAME]; check.main(LINES, heights, eyes, box, solid=('HeroStone', 'HeroStep', 'HeroRoof'), more=own)
