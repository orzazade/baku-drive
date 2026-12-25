"""Is the hotel good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <QafqazHotel.glb> hit=<QafqazHotelHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
LINES = json.load(open(os.path.join(here, 'lines.json'))) if os.path.exists(os.path.join(here, 'lines.json')) else {}
HEIGHTS = {'all heights': (-1e9, 1e9), 'shops, .3 to 3 m': (.3, 3.), 'canopies, 4 to 5 m': (4., 5.), 'floors, 10 to 36 m': (10., 36.), 'top storey, 46 to 52 m': (46., 52.), 'arched roofs, 54 to 64 m': (54., 64.), 'drum and frame, over 66 m': (66., 1e9)}
ring = check.ring; EYES = ring(110, 1.6) + ring(75, 1.6, shift=.13) + ring(140, 80., 12, .2) + [(x, -34., 1.6) for x in range(-50, 50, 9)] + [(x, 30., 1.6) for x in range(-50, 50, 9)] + [(x, -13.6, 1.6) for x in range(-14, 26, 5)]; BOX = ((-38., -18., .3), (36.6, 16., 74.))


def own(say, P, F, M, names, N):
    at = lambda *b: P[np.all([(P[:, i] > lo) & (P[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]; near = lambda what, got, want, off=.06: say(abs(got - want) < off, f'{what} {got:.2f} m; wanted {want:.2f}')
    say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m')
    near('front pier of the tower', at((-36.6, -34), (-15.9, -15.7), (50, 60))[:, 2].max(), S.PIER[0][2] + .06); near('second step', at((-22, -19.6), (-12.25, -12.1), (54, 62))[:, 2].max(), S.PIER[1][2] + .06); near('tower', at((-19.7, -19.4), (-8.35, 3.3), (60, 67))[:, 2].max(), S.PIER[2][2] + .06)
    for i, (front, _, mid, _, _) in enumerate(S.ARCH): near(f'arched roof {i + 1}', at((-28.5, -27.4), (front - .3, front + .2), (mid - 1.5, mid + 1.5))[:, 2].max(), mid)
    near('glass of the third tier', at((-15, 9), (S.Y3 - .5, S.Y3 - .2), (50, 62))[:, 2].max(), S.TOP3); [near(f'white wall, step {i + 1}', at((x1 - 2, x1 + .05), (S.WALL - .1, S.WALL + .1), (top - 2, top + 2))[:, 2].max(), top + .06) for i, (_, x1, top) in enumerate(S.STEPS)]


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, BOX, solid=('HeroStone', 'HeroStep', 'HeroRoof'), more=own)
