"""Is HeydarPalace.glb good enough for the game? The checks are in kit/check.py, the numbers of the palace here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HeydarPalace.glb> [hit=<HeydarPalaceHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from sizes import *
# (low x, high x, low y, high y) in metres between two heights; y runs to the back, the front frame stands at -32.7. The first model was a plain box (README.md): these are the numbers of the photographs and of the outline on the map.
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 13 to 16 m': (13., 16.), 'roof, 22 to 24 m': (22., 24.), 'terrace, 0.4 to 1.4 m': (.4, 1.4)}
LINES = {'all heights': [-31.7, 31.7, -42.953, 55.09], 'walls, 13 to 16 m': [-28.549, 28.549, -32.704, 38.398], 'roof, 22 to 24 m': [-24.912, 24.912, -11.4, 30.998], 'terrace, 0.4 to 1.4 m': [-31.348, 31.348, -42.311, 54.47]}      # measured on the model whose corners were solved from the photos; not the first outline (README)
EYES = check.ring(85, 1.6, y=8) + check.ring(62, 1.6, shift=.13, y=8) + [(x, -48., 1.6) for x in range(-30, 32, 6)] + [(x, 62., 1.8) for x in range(-30, 32, 8)] + [(s*40, y, 1.6) for s in (-1, 1) for y in range(-30, 60, 10)] + check.ring(130, 80., 12, .2) + check.ring(80, 55., 12, .4)


def known(say, P, F, M, names, N):
    """Sizes read off the photographs with eight solved cameras (README.md)."""
    of = lambda *k: np.isin(np.arange(len(P)), F[np.isin(M, [i for i, n in enumerate(names) if n in k])]); stone, clay, slab = of('HeroStone'), of('HeroClay'), of('HeroStep'); Y = P[:, 1] + BACK_Y; x, z = P[:, 0], P[:, 2]
    fr = stone & (abs(Y) < .3) & (z > 17); ends = stone & (Y > 77.2) & (z > 3) & (z < 5)
    for what, is_, want, off in (('width of the front', np.ptp(x[fr]), 2*W, .1), ('top of the front frame', z[fr].max(), TOP, .1), ('highest edge at the back', z[stone & (abs(Y - YK) < .6)].max(), ZK, .15), ('foot of the red fields', z[clay & (Y < 6)].min(), 10.56, .1), ('floor before the doors', z[slab & (abs(x) < 20) & (abs(Y) < 1.2)].max(), FLOOR, .03), ('foot of the ribs of the back', z[ends & (abs(x) < 14.2) & (z > 4.2)].min(), RIB_END, .12), ('end of the side walls', z[ends & (abs(x) > 17.4)].min(), FLANK_END, .12)):
        say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-26, -31, 2.5), (26, 28, 17.)), solid=('HeroStone', 'HeroClay', 'HeroStep', 'HeroRoof'), more=known, hull_slack=.6)
