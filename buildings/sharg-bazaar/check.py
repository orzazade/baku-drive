"""Is ShargBazaar.glb good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ShargBazaar.glb> [hit=<ShargBazaarHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
sys.path.append(here)
import bazaar
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says where the sizes come from.
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 2 to 3.4 m': (2., 3.4), 'domes, 9 to 11 m': (9., 11.), 'gate and towers, 13.5 to 15 m': (13.5, 15.)}
FOOT_WAS = {'all heights': (-51.65, 52.749, -54.16, 52.68), 'walls, 2 to 3.4 m': (-51.0, 49.4, -49.2, 52.68), 'domes, 9 to 11 m': (-45.58, 48.779, -48.579, 32.22), 'gate and towers, 13.5 to 15 m': (-45.58, 42.927, -42.727, 31.152)}
BOX = ((-46, -48, .3), (50, 33, 18.))
SOLID = ('HeroStud', 'HeroStone', 'HeroPave', 'HeroConcrete', 'HeroRoof')
EYES = check.ring(95., 1.7, 22, .07) + check.ring(140., 45., 14, .1) + check.ring(80., 60., 8, .3) + [(x, -56., 1.7) for x in range(-50, 56, 15)] + [(-60., y, 1.7) for y in (-40, -15, 10, 35)] + [(-24., -42.9, 5.7), (0., -37., 5.7), (14., -39., 5.7), (-2., -40., 4.4), (3.5, -45., 2.6), (22., -39.5, 5.7), (-46., 0., 5.7), (-10., 28., 5.7)]


def known(say, P, F, M, names, N):
    """The sizes that the solved photographs gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; near = lambda q, x, y, r: q[np.hypot(q[:, 0] - x, q[:, 1] - y) < r]
    stud, rib, stone = of('HeroStud'), of('HeroConcrete'), of('HeroStone'); D = bazaar.DOMES
    for n, x, y, z in (('dome behind the parking place', -18.3, -4.4, 23.23), ('dome in the north', 5., 18., 20.43), ('dome beside the gate', 15.6, -22.8, 19.03), ('dome of the round house', 39.2, -39., 14.23), ('corner dome', -32.2, -35.2, 13.53)):
        q = near(rib, x, y, .70); q = q[q[:, 2] > 5]; is_ = np.sort(np.unique(np.round(q[:, 2], 2)))[-2:]; say(np.abs(is_ - z).min() <= .12, f'{n}: top at {is_[np.abs(is_ - z).argmin()]:.2f} m, wanted {z:.2f} (at most 0.12 beside it)')
    k = sum(len(near(stud[stud[:, 2] > d[5] - .6], d[0], d[1], 3.2)) > 3 for d in D.values()); say(k == 16, f'{k} domes, counted 16 on the photographs')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=.95)
