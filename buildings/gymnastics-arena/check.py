"""Is GymnasticsArena.glb good enough for the game? The checks are in kit/check.py, the numbers of the arena here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <GymnasticsArena.glb> [hit=<GymnasticsArenaHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
A = np.radians(11.)
def p(u, v, z): return (-5 + u*np.cos(A) - v*np.sin(A), u*np.sin(A) + v*np.cos(A), z + 3.3)        # own axis -> model; z from the floor of the hall
def look(u, v, z): return p(u, v, z - 3.3)
HEIGHTS = {'all heights': (-1e9, 1e9), 'the edge of the roof': (17.5, 1e9)}; LINES = {'all heights': (-71.311, 70.031, -103.202, 88.957), 'the edge of the roof': (-60.450, 61.150, -84.090, 47.685)}
EYES = check.ring(135, 1.6, 14, .1) + check.ring(260, 3., 12) + check.ring(300, 110., 10, .2) + check.ring(160, 160., 6, .4) + [look(*q) for q in ((0., -98., 3.2), (34., -92., 1.6), (-30., -92., 5.), (68., -30., 5.), (-68., -30., 5.), (66., 20., 5.), (-62., 30., 5.), (48., 70., 5.), (-46., 74., 5.), (0., 90., 1.6), (0., -95., 9.))]
# Read off the photograph of the front with the solved camera and off the map (README.md, "Shape"), not off the model: u, v, height over the floor of the hall, how far off the nearest corner may be
KNOWN = {'nose of the wall (map)': (0., -83.4, 9.84, .15), 'widest place, right (map)': (58.6, -36., 9.84, .15), 'widest place, left (map)': (-58.6, -36., 9.84, .15), 'back corner, right (map)': (34.2, 77.2, 9.84, .4), 'back corner, left (map)': (-34.2, 77.2, 9.84, .4),
         'top ribbon, outer pipe, right': (31.68, -80.61, 13.3, .4), 'top ribbon, outer pipe, left': (-26.99, -81.79, 9.6, .4), 'top ribbon, its tip at the right edge': (45.48, -72.31, 12.6, .6), 'middle ribbon, inner pipe': (5.80, -83.68, 10.5, .4),
         'low ribbon, outer pipe': (4.91, -85.19, 2.4, .4), 'low ribbon, its dip on the left': (-41.94, -73.11, 2.7, .6), 'mast on the right': (31.76, -76.09, 17.1, .5), 'mast on the left': (-33.99, -74.92, 17.1, .5), 'front step, left corner': (-14.7, -98.9, -2., .5),
         'front step, right corner': (10.4, -98., -1.85, .6), 'beige wall, near corner': (6., -106.3, -2.36, .3), 'beige wall, right corner': (21.5, -98.3, -2.3, .4), 'pale slab, low right corner': (28.8, -88., -2.45, .9)}


def dist(q, T):
    """Distance from a spot to the nearest of these triangles, from a grid of spots on each."""
    g = np.array([(i/12, j/12) for i in range(13) for j in range(13 - i)]); X = T[:, None, 0] + g[None, :, :1]*(T[:, None, 1] - T[:, None, 0]) + g[None, :, 1:]*(T[:, None, 2] - T[:, None, 0]); return float(np.sqrt(((X - q)**2).sum(2)).min())


def shape(say, P, F, M, names, N):
    T = P[F]; m = T.mean(1)
    for k, (u, v, z, off) in KNOWN.items(): q = np.array(p(u, v, z)); d = dist(q, T[np.abs(m - q).max(1) < 12]); say(d <= off, f'{k}: the model passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    for n in ('Blue', 'Red', 'Green'): s = P[np.unique(F[M == names.index('HeroRibbon' + n)])]; say(len(s) > 1000 and s[:, 2].min() < 3.4, f'ribbon {n.lower()}: from {s[:, 2].min():.2f} to {s[:, 2].max():.2f} m, down to the terrace at its end')
    say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m, 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-85, -108, 0.), (85, 95, 22.)), solid=('HeroStone', 'HeroSteel', 'HeroFrame', 'HeroRoof', 'HeroPave', 'HeroRibbonBlue', 'HeroRibbonRed', 'HeroRibbonGreen'), more=shape, hull_slack=1.2)
