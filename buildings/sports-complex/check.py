"""Is HeydarSportsComplex.glb good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HeydarSportsComplex.glb> [hit=<HeydarSportsComplexHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says where the sizes come from.
HEIGHTS = {'all heights': (-1e9, 1e9), 'feet of the crown, 0.1 to 0.6 m': (.1, .6), 'waist of the crown, 19 to 20.5 m': (19., 20.5), 'points, 28 to 30 m': (28., 30.)}
FOOT_WAS = {'all heights': (-120.91, 66.935, -93.43, 99.65), 'feet of the crown, 0.1 to 0.6 m': (-120.85, 63.526, -80.9, 99.6), 'waist of the crown, 19 to 20.5 m': (-58.545, 58.545, -58.545, 58.545), 'points, 28 to 30 m': (-60.391, 60.391, -60.391, 60.391)}
BOX = ((-120, -90, .3), (66, 98, 29.))
SOLID = ('HeroMesh', 'HeroWhite', 'HeroStone', 'HeroConcrete', 'HeroPlaster', 'HeroRoof')
EYES = check.ring(76., 1.7, 20, .07) + check.ring(63., 2.1, 16, .11)[:0] + check.ring(110., 1.7, 14, .2) + check.ring(170., 60., 12, .1) + check.ring(75., 45., 8, .3) + [(-140., y, 1.7) for y in (-70, -20, 30, 80, 120)] + [(-76., -45., 1.7), (-76., 40., 1.7), (0., -99., -2.), (12., -95., -.5)]
EYES = [e for e in EYES if not (-122 < e[0] < -61 and -56 < e[1] < 101 and e[2] < 16 and not (e[0] > -82 and not -21 < e[1] < 17))]


def known(say, P, F, M, names, N):
    """The sizes that the solved photographs and the map gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; mesh, beam, white = of('HeroMesh'), of('HeroBeam'), of('HeroWhite'); r = lambda q: np.hypot(q[:, 0], q[:, 1])
    for what, is_, want, off in (('points of the mesh', mesh[:, 2].max(), 29.50, .05), ('radius of the feet', r(mesh[mesh[:, 2] < .6]).max(), 64.0, .25), ('radius of the waist', r(mesh[(mesh[:, 2] > 18) & (mesh[:, 2] < 21)]).max(), 58.45, .15), ('front of the canopies', r(white[np.abs(white[:, 0]) < .5]).max(), 66.93, .06)):
        say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, wanted {want:.2f} (at most {off:.2f} beside it)')
    a = np.degrees(np.arctan2(*beam[beam[:, 2] > 29.5][:, 1::-1].T)); n = len(np.unique(np.round((a + 92.5)/5) % 72)); say(n == 72, f'{n} points on the crown, counted 72 on the photographs')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=.60)
