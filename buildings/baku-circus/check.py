"""Is the circus good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <BakuCircus.glb> hit=<BakuCircusHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .5 to 1.4 m': (.5, 1.4), 'band, 11.5 to 12 m': (11.5, 12.05), 'hoods, over 26 m': (26., 1e9)}
LINES = json.load(open(os.path.join(here, 'lines.json'))).get('BakuCircus', {})          # low x, high x, low y, high y at these heights
EYES = check.ring(75, -3.8) + check.ring(44, 1.6, shift=.13) + check.ring(95, 45., 12, .2) + [(x, -36., 1.6) for x in range(-12, 13, 4)] + [(x, -28.2, 1.6) for x in (-9., -4.6, 0., 4.6, 9.)]


def own(say, P, F, M, names, N):
    r = np.hypot(P[:, 0], P[:, 1]); q = (P[:, 2] > .5) & (P[:, 2] < 1.4); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the terrace')
    say(abs(r[q].max() - 31.1) < .06, f'radius over the fins {r[q].max():.2f} m; from photographs 31.1 (map: 30.3 to 30.6, first model 31.09)')
    k = (P[:, 2] > 11.9) & (P[:, 2] < 12.2) & (r > 29.9); say(abs(r[k].max() - S.WALL - .07) < .05, f'radius of the high band {r[k].max():.2f} m')
    c = P[(r < 3.3) & (P[:, 2] < 29.)][:, 2].max(); say(abs(c - 26.64) < .1, f'top of the roof {c:.2f} m'); z = P[:, 2].max(); say(abs(z - S.MAST) < .1, f'top of the mast {z:.2f} m; first model 30.5')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-29., -29., .3), (29., 29., 20.)), solid=('HeroStone', 'HeroStep', 'HeroZinc'), more=own)
