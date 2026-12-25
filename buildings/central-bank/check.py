"""Is the bank good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CentralBank.glb> hit=<CentralBankHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
HEIGHTS = {'foot, 0 to 3 m': (0., 3.), 'bank, 12 to 42 m': (12., 42.), 'upper storey and towers, 46 to 48 m': (46., 48.), 'towers, 50 to 52 m': (50., 52.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 0 to 3 m': [-34.06, 34.06, -31.62, 26.06], 'bank, 12 to 42 m': [-22.599, 22.599, -24.18, 8.16], 'upper storey and towers, 46 to 48 m': [-22.598, 22.598, -19.545, 8.16], 'towers, 50 to 52 m': [-22.598, 22.598, -19.545, -2.87], 'all heights': [-34.06, 34.06, -33.589, 26.06]}


def more(say, P, F, M, names, N):
    say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m'); at = lambda k: P[np.unique(F[M == names.index(k)])]; g, b = at('Glass'), at('Black')
    say(abs(b[b[:, 2] < 52.31][:, 2].max() - 52.3) < .06, f'black towers {b[b[:, 2] < 52.31][:, 2].max():.2f} m high, photographs 52.3')
    for z, want, name, some in ((40., 24.15, 'sharp corners of the front', lambda q: -q[:, 1].min()), (40., 8.13, 'sharp corner of the back', lambda q: q[:, 1].max()), (44.8, 44.9, 'front', lambda q: q[abs(q[:, 1] + 22) < 2][:, 2].max()), (48.7, 48.8, 'upper storey', lambda q: q[abs(q[:, 1]) < 5][:, 2].max())):
        v = some(g[abs(g[:, 2] - z) < 2.]); say(abs(v - want) < .12, f'{name}: {v:.2f} m, photographs {want}')
    for name, p, n in (('front fold', shape.A, np.array([1, 1])/2**.5), ('front fold, outer side', shape.A, np.array([1, -1])/2**.5), ('back wall', shape.G, np.array([1, 1])/2**.5)):          # all of them stand at 45 degrees
        for s in (1, -1): q = g[(g[:, 2] > 12) & (g[:, 2] < 40)][:, :2]*[s, 1]; d = abs((q - p)@n); k = (d < .05).sum(); say(k > 250, f'{name}, {"right" if s > 0 else "left"}: {k} corners of panes on the line at 45 degrees')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(75, 1.6, 14, 0., 0, -8) + ring(130, 8., 12, .2, 0, -8) + ring(420, 25., 10, .1) + ring(120, 60., 10, .3) + ring(110, 130., 8), ((-34, -34, .5), (34, 26, 52.5)), solid=('White', 'Stone', 'Glass', 'Frame', 'Black', 'Dark'), more=more, hull_slack=.6,
                                          ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
