"""Is WhiteCityHotel.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <WhiteCityHotel.glb> [hit=<WhiteCityHotelHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs from the sea to the street.
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 7 to 16 m': (7.5, 16.), 'glass storey, 17.5 to 19 m': (17.5, 19.)}
FOOT_WAS = {'all heights': (-102.75, 101.85, -54.32, 60.78), 'walls, 7 to 16 m': (-102.352, 101.452, -54.252, 55.553), 'glass storey, 17.5 to 19 m': (-102.42, 101.52, -54.32, 55.551)}
BOX = ((-102, -54, .3), (101, 55, 21.)); SOLID = ('HeroStone', 'HeroCarve')
EYES = [(x, -72., 1.7) for x in range(-110, 111, 20)] + [(x, 74., 1.7) for x in range(-110, 111, 20)] + [(s*122., y, 1.7) for s in (-1, 1) for y in range(-50, 61, 22)] + [(-3., y, 1.7) for y in (-40, -20, -4, 12)] + [(-62., y, 1.7) for y in (-40, -20)] + [(58., y, 1.7) for y in (-60, -42)] + \
    [(-11.8, 10., 1.7), (6., 10., 1.7)] + check.ring(170, 60., 14, .2) + check.ring(120, 40., 10, .1) + [(-62, 10, 12.), (58, 0, 12.), (-3, 10, 12.)]


def known(say, P, F, M, names, N):
    """The sizes that the solved photographs gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; stone, dark = of('HeroStone'), of('HeroDark'); end = stone[(stone[:, 1] < -54.1) & (stone[:, 0] > 70)]; roof = dark[(dark[:, 1] < -25.6) & (dark[:, 1] > -26.2) & (dark[:, 0] > 70) & (dark[:, 2] > 18)]
    for what, is_, want, off in (('top of the white end of the right wing', end[:, 2].max(), 17.3, .3), ('top of the corner houses', stone[stone[:, 1] > 54.7, 2].max(), 20.6, .3), ('top of the dark roof on the right wing', roof[:, 2].max(), 19.9, .3), ('right wing, how wide', end[:, 0].max() - end[:, 0].min(), 23.9, .5)):
        say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=.60)
