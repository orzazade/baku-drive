"""Is OlympicStadium.glb good enough for the game? The checks are in kit/check.py, the numbers of the stadium here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <OlympicStadium.glb> [hit=<OlympicStadiumHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
p = lambda a, r, z: (r*np.cos(np.radians(a)), r*np.sin(np.radians(a)), z)
HEIGHTS = {'all heights': (-1e9, 1e9), 'the skin and the roof': (17., 1e9)}; LINES = {'all heights': (-207.045, 331.23, -334.822, 331.23), 'the skin and the roof': (-150.9, 150.93, -150.92, 150.9)}
EYES = check.ring(215, 1.6, 12, np.pi/12) + check.ring(420, 2.5, 14) + check.ring(420, 110., 10, .2) + check.ring(330, 200., 6, .4) + [p(a, 162., 8.9) for a in range(8, 360, 30)] + [p(a, 142.4, 8.9) for a in (20., 100., 200., 300.)] + [p(a, 162., 1.6) for a in (30.5, 150.5, 270.5)] + [p(89., 350., 1.8), p(-1., 280., 5.), (0., -20., 2.)]
# Read off the two photographs with the solved cameras (README.md, "Shape"), not off the model: angle, radius, height, how far off the nearest corner may be
KNOWN = {'slit in the top row': (89.35, 150.4, 50.0, .8), 'slit in the bottom row, a half turn on': (-90.65, 145.7, 15.5, .8), 'slit two rows down': (93.35, 149.4, 42.3, .8), 'foot of the bottom row': (92.3, 145.5, 14., .5), 'inner edge of the roof, north': (90., 98.5, 60.4, 1.), 'end of the sun blades, north-east': (41., 88.3, 58.7, 1.), 'edge of the terrace': (45., 168.5, 8.35, .8), 'foot of the northern ramp': (89.35, 331., 0., 1.2), 'foot of the south-western ramp': (-120.65, 380., 0., 1.2)}


def shape(say, P, F, M, names, N):
    for k, (a, r, z, off) in KNOWN.items():
        T = P[F]; q = np.array(p(a, r, z)); near = np.nonzero(np.abs(T.mean(1) - q).max(1) < 25)[0]; from_ = min(float(d) for d in (dist(q, T[near]),)); say(from_ <= off, f'{k}: the model passes {from_*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    s = P[np.unique(F[M == names.index('HeroSkin')])]; r = np.hypot(s[:, 0], s[:, 1]); say(abs(s[:, 2].min() - 13.95) < .15 and abs(s[:, 2].max() - 51.5) < .15, f'skin from {s[:, 2].min():.2f} to {s[:, 2].max():.2f} m (solved 13.95 and 51.50)'); top = r[s[:, 2] > 51.2]; say(abs(np.median(top) - 150.6) < .3, f'skin at the top: radius {np.median(top):.2f} m (map 150.6)')
    f = F[M == names.index('HeroSkin')]; k = np.round(P*2000).astype(np.int64); _, w = np.unique(k, axis=0, return_inverse=True); w = w.ravel()[f]; up = np.arange(w.max() + 1)
    while True:
        low = np.minimum(np.minimum(up[w[:, 0]], up[w[:, 1]]), up[w[:, 2]]); new = up.copy()
        for i in range(3): np.minimum.at(new, w[:, i], low)
        if (new == up).all(): break
        up = new
    n = len(np.unique(up[w[:, 0]])); say(n == 600, f'{n} cushions (600: ten rows of sixty)'); say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m, 3 m below the ground')


def dist(q, T):
    """Distance from a spot to the nearest of these triangles, from a grid of spots on each."""
    g = np.array([(i/12, j/12) for i in range(13) for j in range(13 - i)]); X = T[:, None, 0] + g[None, :, :1]*(T[:, None, 1] - T[:, None, 0]) + g[None, :, 1:]*(T[:, None, 2] - T[:, None, 0]); return np.sqrt(((X - q)**2).sum(2)).min()


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-165, -165, 0.), (165, 165, 61.)), solid=('HeroSkin', 'HeroSteel', 'HeroConcrete', 'HeroRoof', 'HeroDark', 'HeroPave', 'HeroLamp'), more=shape, hull_slack=1.2)
