"""Is KorogluMetro.glb good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <KorogluMetro.glb> [hit=<KorogluMetroHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
sys.path.append(here)
import hall
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says where the sizes come from.
HEIGHTS = {'all heights': (-1e9, 1e9), 'granite foot and glass, 1.6 to 3 m': (1.6, 3.), 'glass, 10 to 12 m': (10., 12.), 'the high corner, 19 to 21 m': (19., 21.)}
FOOT_WAS = {'all heights': (-84.597, 45.305, -83.838, 37.397), 'granite foot and glass, 1.6 to 3 m': (-41.159, 22.6, -76.682, 25.257), 'glass, 10 to 12 m': (-29.273, 0.295, -20.354, 19.54), 'the high corner, 19 to 21 m': (-23.382, -20.451, -20.474, -17.566)}
BOX = ((-24, -21, .3), (24, 26, 20.))
SOLID = ('HeroGlass', 'HeroStone', 'HeroBlocks', 'HeroGranite', 'HeroConcrete')
EYES = check.ring(80., 1.7, 22, .07) + check.ring(120., 45., 14, .1) + check.ring(60., 60., 8, .3) + [tuple(hall.yard(a, d)) + (1.7,) for a, d in ((-30., 20.), (30., 20.), (-20., 36.), (20., 36.), (0., 45.), (0., -6.), (-20., -6.), (20., -6.))] + [tuple(w.flat(s, o)) + (1.8,) for w in hall.SIDES for s, o in ((hall.MID, 8.), (hall.MID, 1.), (hall.MID - 3., 1.5), (6., 3.), (38., 3.))]


def known(say, P, F, M, names, N):
    """The sizes that the solved photographs gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; glass, post = of('HeroGlass'), of('HeroSteel')
    say(abs(glass[:, 2].max() - 20.25) < .1, f'glass up to {glass[:, 2].max():.2f} m, wanted 20.25')
    for k, (x, y) in {'high corner': (-23.2, -20.3), 'corner to the bus stands': (22.8, -20.3), 'corner to the avenue': (-18.39, 25.45)}.items():
        d = np.hypot(glass[:, 0] - x, glass[:, 1] - y).min(); say(d < .15, f'{k}: glass begins {d:.2f} m beside the measured place (at most 0.15)')
    for i, w in enumerate(hall.SIDES):
        q = post[np.abs(post[:, 2] - 5.58) < .03][:, :2] - hall.T; s, o = q@w.e, q@w.n; k = np.abs(s - 23.75) < 1.; say(abs(o[k].max() - 5.75) < .1, f'canopy {i + 1}: stands out {o[k].max():.2f} m, wanted 5.75'); k = (o > -.04) & (np.abs(s - 23.75) < 8)
        say(abs(s[k].min() - 18.) < .7 and abs(s[k].max() - 29.5) < .7, f'canopy {i + 1}: from {s[k].min():.2f} to {s[k].max():.2f} m, wanted 18.0 to 29.5')
    say(P[:, 2].min() <= -1., f'foot at {P[:, 2].min():.2f} m, at least 1 m below the ground; passages run under it')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=.40)
