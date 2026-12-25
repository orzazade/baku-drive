"""Is the house good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ChocolateTower.glb> [hit=<ChocolateTowerHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
SOLID = ('HeroTile', 'HeroPlaster', 'HeroGlass', 'HeroConcrete', 'HeroPave')
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; README.md says where the sizes come from.
HEIGHTS = {'all heights': (-1e9, 1e9), 'ground, 0 to 2 m': (0., 2.), 'flats, 20 to 60 m': (20., 60.), 'upper flats, 64 to 70 m': (64., 70.), 'above the roofs': (72.5, 90.)}
WAS = {'all heights': (-35.75, 39.8, -39.3, 41.35), 'ground, 0 to 2 m': (-35.45, 39.8, -39.2, 41.35), 'flats, 20 to 60 m': (-35.75, 35.5, -39.3, 39.8), 'upper flats, 64 to 70 m': (-35.75, 35.52, -38.02, 39.8), 'above the roofs': (-29.8, 32.655, -35.7, 22.3)}
BOX = ((-35.6, -39.4, .3), (39.9, 41.4, 72.))
EYES = check.ring(130., 1.7, 22, .07) + check.ring(190., 110., 14, .1) + check.ring(90., 100., 8, .3) + [(x, -56., 1.7) for x in (-30, -15, 0, 15, 30)] + [(54., y, 1.7) for y in (-30, 0, 30)] + [(-50., y, 1.7) for y in (-30, 0, 30)] + [(x, 55., 1.7) for x in (-25, 0, 25)] + [(34., 31., 10.3), (-2., 24., 10.3), (14., -8., 10.3), (28., 5., 10.3), (-13., -8., 10.3)]


def known(say, P, F, M, names, N):
    """The sizes that the photographs and the map gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    t = of('HeroTile', 'HeroPlaster'); w = t[(t[:, 2] > 25) & (t[:, 2] < 60) & (t[:, 1] < -20.)]; q = np.ptp(w[:, 0]); say(abs(q - 70.9) < .15, f'long wing {q:.2f} m along the avenue, solved 70.9')
    e = of('HeroPlaster'); e = e[(e[:, 0] > 35.4) & (e[:, 2] > 25) & (e[:, 2] < 60)]; q = e[:, 1].max() + 38; say(abs(q - 21.7) < .15, f'end wall reaches {q:.2f} m from the avenue, solved 21.7')
    b = t[(t[:, 2] > 25) & (t[:, 2] < 45)]; q = b[:, 1].max() + 38; say(76.4 < q < 78.2, f'second wing reaches {q:.2f} m from the avenue, solved 76.6 and its small balconies'); say(abs(t[:, 2].max() - 72.8) < .7, f'walls up to {t[:, 2].max():.2f} m, solved 72.2')
    s = e[np.abs(e[:, 0] - 35.5) < .02]; h = np.unique(np.round(s[(np.abs(s[:, 1] + 38 - 2.68) < .02), 2], 2)); say(len(h) and np.abs(h - 54.23).min() < .05, 'the stripes on the end wall step where the photograph has them')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=1.6)
