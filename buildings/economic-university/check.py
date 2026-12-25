"""Is the house of the University of Economics good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <EconomicUniversity.glb> hit=<EconomicUniversityHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, -.2 to 1.2 m': (-.2, 1.2), 'main floor, 8 to 10 m': (8., 10.), 'roof edge, 16.7 to 17.2 m': (16.7, 17.2), 'domes, over 24 m': (24., 1e9)}
LINES = json.load(open(os.path.join(here, 'lines.json'))) if os.path.exists(os.path.join(here, 'lines.json')) else {}
EYES = check.ring(110, 1.6) + check.ring(82, 1.6, shift=.13) + check.ring(130, 60., 12, .2) + [(x, -52. + abs(x)*.12, 1.6) for x in range(-40, 44, 7)] + [(-66., y, 1.6) for y in range(-20, 36, 8)] + [(-8., 14., 1.6), (-24., 2., 1.6), (18., -8., 1.6)]


def own(say, P, F, M, names, N):
    at = lambda z0, z1, *b: P[(P[:, 2] > z0) & (P[:, 2] < z1) & np.all([(P[:, i] > lo) & (P[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]
    say(P[:, 2].min() <= S.FOOT + .01, f'foot at {P[:, 2].min():.2f} m: 3 m below the lowest ground, which is about -2.1 at the lane')
    q = at(.4, 1.6, (-14., 14.), (-42., S.FRONT - .02)); w = np.ptp(q[:, 0]) if len(q) else 0.; say(abs(w - 2*S.HALF - .26) < .1, f'width of the middle part at the ledge of its foot {w:.2f} m (map: 22.5 for the wall, the ledge stands out 13 cm)')
    for what, box, z, want in (('top of the cornice of the wings', ((20., 40.), (-45., -25.)), (16.9, 17.16), S.CORN), ('top of the balustrade of the middle', ((-14., -8.), (-43., -38.)), (20.4, 21.6), 21.03), ('needle of the left dome', ((-9., -3.), (-39., -32.)), (28., 40.), 34.2), ('needle of the right dome', ((3., 10.), (-39., -32.)), (28., 40.), 34.2)): h = at(*z, *box)[:, 2].max(); say(abs(h - want) < .08, f'{what} {h:.2f} m; from photographs {want}')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-60., -40., .3), (60., 38., 16.)), solid=('HeroStone', 'HeroStep', 'HeroZinc'), more=own)
