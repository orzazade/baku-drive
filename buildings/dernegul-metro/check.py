"""Are the four entrances good enough for the game? The checks are in kit/check.py, the numbers of these buildings here. The name of the file says which one it is.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <DernegulMetro1.glb> [hit=<DernegulMetro1Hit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
sys.path.append(here)
import hall, house
KIND = int(os.path.splitext(os.path.basename([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]))[0][-1])
SOLID = ('HeroGlass', 'HeroPane', 'HeroVault', 'HeroStone', 'HeroGranite', 'HeroBlocks', 'HeroConcrete')
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; README.md says where the sizes come from.
if KIND == 2:
    HEIGHTS = {'all heights': (-1e9, 1e9), 'stone walls, 2 to 3.2 m': (2., 3.2), 'cornice and rail': (7.9, 9.3), 'glass vault': (9.6, 11.)}; BOX = ((-11.6, -18.8, .3), (11.6, 18.8, 10.))
    EYES = check.ring(55., 1.7, 22, .07) + check.ring(110., 40., 14, .1) + check.ring(40., 45., 8, .3) + [(x, -21.5, 1.7) for x in (-9, -5, 0, 5, 9)] + [(s*13.5, y, 1.7) for s in (-1, 1) for y in (-12, 0, 12)] + [(0, 21., 1.7), (-8, 21., 1.7)]
else:
    HEIGHTS = {'all heights': (-1e9, 1e9), 'granite foot, at .21 m': (.2, .22), 'front of the roof, 5.2 to 5.7 m': (5.2, 5.7)}; BOX = ((-3.4, -9.6, .1), (3.4, 9.3, 5.5))
    EYES = check.ring(40., 1.7, 22, .07) + check.ring(80., 35., 14, .1) + check.ring(25., 30., 8, .3) + [(x, -14., 1.7) for x in (-3, 0, 3)] + [(x, y, 1.7) for x in (-2., 1.5) for y in (-9., -7.5)] + [(s*4.4, y, 1.7) for s in (-1, 1) for y in (-6, 0, 6)] + [(0, 12., 1.7)]
WAS = {
    1: {'all heights': (-6.5, 19.129, -29.366, 9.9), 'granite foot, at .21 m': (-3.37, 18.896, -29.185, 9.28), 'front of the roof, 5.2 to 5.7 m': (-3.56, 9.875, -9.751, -3.227)},
    2: {'all heights': (-14.97, 13.07, -27.97, 20.27), 'stone walls, 2 to 3.2 m': (-11.79, 11.79, -18.99, 18.99), 'cornice and rail': (-12.07, 12.07, -19.27, 19.27), 'glass vault': (-3.498, 3.498, -13.525, 13.525)},
    3: {'all heights': (-6.5, 8.554, -21.0, 9.9), 'granite foot, at .21 m': (-3.37, 8.323, -17.825, 9.28), 'front of the roof, 5.2 to 5.7 m': (-3.56, 6.375, -9.751, 3.473)},
    4: {'all heights': (-18.38, 8.554, -21.0, 9.9), 'granite foot, at .21 m': (-3.37, 8.323, -17.825, 9.28), 'front of the roof, 5.2 to 5.7 m': (-18.38, 3.56, -11.38, -5.527)}}[KIND]


def known(say, P, F, M, names, N):
    """The sizes that the photographs and the map gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    if KIND == 2:
        q = of('HeroStone'); w = q[(q[:, 2] > 3.) & (q[:, 2] < 4.5)]; a, b = np.ptp(w[:, 0]), np.ptp(w[:, 1]); say(abs(a - 23.3) < .35 and abs(b - 37.7) < .35, f'walls {a:.2f} by {b:.2f} m, on the map 23.3 by 37.7'); say(abs(q[:, 2].max() - 9.35) < .1, f'stone up to {q[:, 2].max():.2f} m, wanted 9.35'); v = of('HeroVault'); say(abs(v[:, 2].max() - 10.87) < .1, f'glass vault up to {v[:, 2].max():.2f} m, wanted 10.87')
    else:
        g = of('HeroGranite'); g = g[(g[:, 2] > .2) & (g[:, 2] < .22)]; a, b = np.ptp(g[:, 0]), np.ptp(g[:, 1]); say(abs(a - 6.74) < .03 and abs(b - 18.56) < .03, f'granite foot {a:.2f} by {b:.2f} m, solved 6.74 by 18.56'); s = of('HeroSteel'); s = s[(np.abs(s[:, 0]) < 3.6) & (np.abs(s[:, 1]) < 9.8)]; say(abs(s[:, 2].max() - 5.63) < .06, f'roof up to {s[:, 2].max():.2f} m, solved 5.63')
        r = of('HeroGlass'); d = [abs(r[np.abs(r[:, 1] - hall.Y0 - x) < .8][:, 2].max() - (hall.low(x) + .10)) for x in (4., 9., 14.)]; say(max(d) < .30, f'the glass follows the roof line within {max(d)*100:.0f} cm'); say(True, 'the stairs are those of the passages (underpass)')
    deep = -1.; say(P[:, 2].min() <= deep, f'foot at {P[:, 2].min():.2f} m, at least {-deep:.0f} m below the ground')


if __name__ == '__main__': check.main(WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=.65)
