"""Is the house good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ButaPalace.glb> [hit=<ButaPalaceHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
SOLID = ('HeroAshlar', 'HeroStone', 'HeroPave', 'HeroGlass', 'HeroMirror', 'HeroConcrete')
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; README.md says where the sizes come from.
HEIGHTS = {'all heights': (-1e9, 1e9), 'ground, .1 to .4 m': (.1, .4), 'walls, 3 to 8 m': (3., 8.), 'side portals and great gate, 12.5 to 15.5 m': (12.5, 15.5), 'block of glass, 17 to 22 m': (17., 22.)}
WAS = {'all heights': [-41.53, 41.53, -78.9, 49.15], 'ground, .1 to .4 m': [-26.3, 26.3, -78.9, -46.3], 'walls, 3 to 8 m': [-40.64, 40.64, -48.24, 49.15], 'side portals and great gate, 12.5 to 15.5 m': [-41.53, 41.53, -48.83, 23.5], 'block of glass, 17 to 22 m': [-18.0, 18.0, 8.0, 23.5]}
BOX = ((-40.2, -48.3, .3), (40.2, 48., 9.))
EYES = check.ring(110., 1.7, 26, .07) + check.ring(170., 90., 14, .1) + check.ring(100., 70., 8, .3) + [(x, -57., 1.7) for x in (-36, -24, -12, 0, 12, 24, 36)] + [(s*52., y, 1.7) for s in (-1, 1) for y in (-45, -30, 0, 30)] + [(x, 62., 1.7) for x in (-24, 0, 24)] + [(-8, -84., 1.7), (8, -56., 1.7)]


def known(say, P, F, M, names, N):
    """The sizes that the photograph and the map gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    a = of('HeroAshlar', 'HeroStone', 'HeroMirror'); w = a[(a[:, 2] > 1.) & (a[:, 2] < 8.) & (a[:, 1] < -46.)]; g = np.ptp(w[:, 0]); say(abs(g - 80.) < .3, f'front {g:.2f} m wide, on the map 80')
    h = a[(a[:, 1] > 20) & (a[:, 2] < 9.)]; g = np.ptp(h[:, 0]); say(abs(g - 64.) < .35, f'hall {g:.2f} m wide, on the map 64'); say(abs(a[:, 1].max() - 48.) < .25, f'back at {a[:, 1].max():.2f} m, on the map 48')
    s = of('HeroAshlar'); say(abs(s[:, 2].max() - 15.95) < .06, f'great gate {s[:, 2].max():.2f} m high, solved 15.95'); e = s[np.abs(s[:, 0]) > 20][:, 2].max(); say(abs(e - 12.9) < .06, f'side portals {e:.2f} m, solved 12.9')
    c = of('HeroSteel'); say(abs(c[:, 2].max() - 22.66) < .1, f'block of glass {c[:, 2].max():.2f} m, solved 22.6'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=1.2)
