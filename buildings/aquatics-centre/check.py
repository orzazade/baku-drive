"""Is AquaticsCentre.glb good enough for the game? The checks are in kit/check.py, the numbers of the hall here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <AquaticsCentre.glb> [hit=<AquaticsCentreHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
HEIGHTS = {'all heights': (-1e9, 1e9), 'the terrace': (4.4, 4.6), 'the edge of the roof': (15., 1e9)}; LINES = {'all heights': (-96.4, 96.4, -71.4, 71.4), 'the terrace': (-96.4, 96.4, -71.4, 71.4), 'the edge of the roof': (-77.67, 77.67, -54., 54.)}
GROUND = [(-400, -400, -.005), (400, -400, -.005), (400, 400, -.005), (-400, 400, -.005)], [(0, 1, 2), (0, 2, 3)]
EYES = check.ring(135, 1.6, 16, .1) + check.ring(260, 3., 12) + check.ring(300, 110., 10, .2) + check.ring(170, 170., 6, .4) + check.ring(100, 45., 8, .3) + [(x, g*y, z) for g in (-1, 1) for x, y, z in ((0., 88., 1.6), (30., 72., 1.6), (-50., 76., 1.6), (45., 57., 1.6), (2.3, 63., 1.6), (5., 60., 6.6), (40., 51., 6.6), (-70., 38., 6.6))] + [(g*x, y, z) for g in (-1, 1) for x, y, z in ((112., 0., 1.6), (92., 5., 6.6), (93., 5., 1.6), (90., -16., 6.6))]
# Read off the two photographs with the solved cameras, off the sign with the plan and off the map (README.md, "Shape"), not off the model: x, y, z, how far off the nearest corner may be
KNOWN = {'terrace, front (map)': (0., -59.3, 4.6, .3), 'terrace, back (map)': (30., 56.4, 4.6, .3), 'terrace, north-east end (map)': (96.4, 0., 4.6, .3), 'terrace, south-west end (map)': (-96.4, 0., 4.6, .3), 'near edge of the slot at x 61': (61.05, -12., 22.6, .5), 'near edge of the slot at x 78': (77.6, -12., 14.6, .7),
         'far edge of the slot at x 63': (63., 12., 22.8, .6), 'far edge of the slot at x 86': (86.5, 12., 10.2, .8), 'canopy of the skylight, corner': (86.5, -11.9, 8.9, .8), 'tip of the roof': (91., 12.1, 6.6, .8), 'entrance box, right upper corner': (12.8, -48., 7.9, 1.), 'entrance box, left upper corner': (-13.2, -48., 7.9, 1.),
         'way in, right upper corner': (7.8, -71.2, 3.4, .5), 'way in, left upper corner': (-3.2, -71.3, 3.4, .5), 'foot of the short stairs': (22.2, -69.5, .2, .6), 'gate under the ramp': (-19.6, -69.9, 1.9, .4)}


def dist(q, T):
    """Distance from a spot to the nearest of these triangles, from a grid of spots on each."""
    g = np.array([(i/12, j/12) for i in range(13) for j in range(13 - i)]); X = T[:, None, 0] + g[None, :, :1]*(T[:, None, 1] - T[:, None, 0]) + g[None, :, 1:]*(T[:, None, 2] - T[:, None, 0]); return float(np.sqrt(((X - q)**2).sum(2)).min())


def shape(say, P, F, M, names, N):
    T = P[F]; m = T.mean(1)
    for k, (x, y, z, off) in KNOWN.items(): q = np.array((x, y, z)); d = dist(q, T[np.abs(m - q).max(1) < 9]); say(d <= off, f'{k}: the model passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    say(33. < P[:, 2].max() < 34.6, f'highest point {P[:, 2].max():.2f} m (measured 33 to 34.5)'); say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m, 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-98, -72, 0.), (98, 72, 33.)), solid=('HeroRoof', 'HeroPlate', 'HeroFrame', 'HeroSky', 'HeroGlass', 'HeroWhite', 'HeroClay', 'HeroPave'), more=shape, hull_slack=.3, ground=GROUND)
