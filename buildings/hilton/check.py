"""Is the hotel good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HiltonBaku.glb> hit=<HiltonBakuHit.glb> [list=30] [measure=1]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
# outer lines x0, x1, y0, y1 in the axes of the file, from the solved photographs (README.md)
HEIGHTS = {'foot, 1 to 4 m': (1., 4.), 'slab, 30 to 60 m': (30., 60.), 'band, 74 to 78.4 m': (74., 78.4), 'round top, 89 to 91 m': (89., 91.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 1 to 4 m': [-42.79, 46.45, -14.2, 15.55], 'slab, 30 to 60 m': [-42.55, 46.35, -13.93, 15.53], 'band, 74 to 78.4 m': [-43.16, 46.57, -14.14, 15.74], 'round top, 89 to 91 m': [-12.52, 12.40, -11.01, 13.91], 'all heights': [-43.25, 46.87, -14.6, 23.34]}
STONE = ('HeroStone', 'Metal', 'Glass', 'Frame', 'Dark', 'Roof'); EYES = ring(75, 1.6, 16) + ring(110, 8., 12, .2) + ring(260, 30., 10, .1) + ring(120, 95., 10, .3) + ring(150, 170., 8)


def more(say, P, F, M, names, N):
    say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    g = P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k == 'Glass'])])]; x, y, z = -g[:, 0], -g[:, 1], g[:, 2]; on = (x > -43) & (x < 41) & (y < -9.5) & (z > 25) & (z < 73); r = np.hypot(x - shape.AX, y - shape.AY) - shape.radius(z)
    off = np.minimum(abs(y - shape.front(x)), abs(r))[on]; say(on.sum() > 3000 and np.quantile(off, .99) < .05, f'{on.sum()} corners of front panes lie on the bent wall or the round body')
    T = P[F]; mid = T.mean(1); a = mid[(T[:, :, 2].min(1) < 3) & (T[:, :, 2].max(1) > 3) & (mid[:, 1] > 14.) & (np.hypot(mid[:, 0] + .5, mid[:, 1] - 10.) > 10.)]; n = len({tuple(v) for v in np.round(a[:, :2]/2).astype(int)}); say(n >= 5, f'round columns stand before the door, seen in {n} places')
    say(not ((np.abs(a[:, 0] + .5) < 2.) & (a[:, 1] < 20.)).any(), 'the drive under the round roof is open')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-44., -16., .5), (47., 25., 96.)), solid=STONE, more=more, hull_slack=1.2, ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
