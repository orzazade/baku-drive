"""Is BusTerminal.glb good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <BusTerminal.glb> [hit=<BusTerminalHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the highway. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'shops, 4.4 to 8 m': (4.4, 8.), 'deck, 13 to 15 m': (13., 15.), 'drums and masts, 27 to 30 m': (27., 30.)}
FOOT_WAS = {'all heights': (-166., 117.31, -74.23, 45.), 'shops, 4.4 to 8 m': (-140.32, 117.053, -74.056, 27.26), 'deck, 13 to 15 m': (-120.375, 117.053, -61.0, 45.), 'drums and masts, 27 to 30 m': (-106.27, 111.62, -28.797, 14.008)}
BOX = ((-120, -74, .3), (117, 44, 32.))
SOLID = ('HeroWhite', 'HeroFloor', 'HeroVault', 'HeroSky')
EYES = [(x, y, 1.7) for x, y in ((-160, -8), (-135, 5), (-125, -20), (-130, -66), (-60, -100), (0, -90), (60, -100), (110, -84), (135, -70), (140, -20))] + [(x, -40., 10.) for x in range(-105, 116, 22)] + [(x, -69., 10.) for x in range(-95, 100, 38)] + \
    [(x, y, 16.9) for x, y in ((-112, -25), (-112, 12), (-81, 13), (-81, -28), (-46, 13), (-46, -28), (52, 13), (52, -28), (87, 13), (87, -28), (113, 12), (113, -27), (4, 40), (-15, 25), (20, 22), (3, -26), (3, 8))] + \
    [(x, 62., 17.) for x in range(-130, 131, 26)] + [(x, 30., 9.8) for x in (-100, -70, -40, 40, 80, 110)] + check.ring(190, 70., 14, .2) + [(267., 152., 45.)]


def known(say, P, F, M, names, N):
    """The sizes that the solved photographs gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; blue, white, steel = of('HeroBlue'), of('HeroWhite'), of('HeroSteel')
    for what, is_, want, off in (('top of the drums', blue[:, 2].max(), 26.6, .1), ('top of the columns', steel[:, 2].max(), 37.3, .1), ('foot of the white edge of the deck', white[(white[:, 0] < -120) & (white[:, 2] > 10), 2].min(), 12.35, .1), ('top of the vault', of('HeroVault')[:, 2].max(), 26., .1)):
        say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=.60)
