"""Is the house of the Institute of Manuscripts good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Manuscripts.glb> hit=<ManuscriptsHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, -.2 to 1.2 m': (-.2, 1.2), 'upper floor, 7 to 8.4 m': (7., 8.4), 'eaves of the wings, 10.5 to 10.9 m': (10.5, 10.9), 'middle and later floor, 13.2 to 13.8 m': (13.2, 13.8)}
LINES = json.load(open(os.path.join(here, 'lines.json'))) if os.path.exists(os.path.join(here, 'lines.json')) else {}
EYES = check.ring(80, 1.6) + check.ring(60, 1.6, shift=.13) + check.ring(100, 45., 12, .2) + [(x, -38. + abs(x)*.15, 1.6) for x in range(-30, 34, 6)] + [(-33., y, 1.6) for y in range(-20, 20, 7)] + [(33., y, 1.8) for y in range(-20, 28, 7)] + [(-8., 5., 1.6), (8., 5., 1.6), (-3., 24., 1.6)]


def own(say, P, F, M, names, N):
    at = lambda z0, z1, *b: P[(P[:, 2] > z0) & (P[:, 2] < z1) & np.all([(P[:, i] > lo) & (P[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]
    say(P[:, 2].min() <= S.FOOT + .01, f'foot at {P[:, 2].min():.2f} m: 3 m below the lowest ground, which is about -1.8 at the left front corner')
    q = at(.4, 1.6, (-10., 10.), (-27.4, S.FRONT - .03)); w = np.ptp(q[:, 0]) if len(q) else 0.; say(abs(w - (S.XR - S.XL) - .1) < .12, f'width of the middle part at its foot {w:.2f} m (map: 15.5)')
    for what, box, z, want in (('top of the cornice of the left wing', ((-26., -12.), (-24., -23.)), (10.5, 11.2), 10.80), ('teeth of the middle', ((-5., 5.), (-27.5, -26.)), (13.2, 14.6), 13.75), ('posts at its corners', ((-8., -7.), (-27.5, -26.)), (13.2, 14.6), 14.02), ('eaves of the floor over the right wing', ((14., 26.4), (-18.95, -18.6)), (13., 14.05), 14.0)):
        h = at(*z, *box)[:, 2].max(); say(abs(h - want) < .08, f'{what} {h:.2f} m; from photographs {want}')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-27., -26., .3), (27., 26., 9.5)), solid=('HeroStone', 'HeroStep', 'HeroZinc'), more=own)
