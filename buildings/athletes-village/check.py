"""Are the houses of the Athletes Village good enough for the game? The checks are in kit/check.py, the numbers of these three houses here. The name of the file says which house.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <VillageCourt.glb> hit=<VillageCourtHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
NAME = os.path.basename([a for a in sys.argv[sys.argv.index('--') + 1:] if a.endswith('.glb') and '=' not in a][0])[:-4]
file = os.path.join(here, 'lines.json'); LINES = json.load(open(file)).get(NAME, {}) if os.path.exists(file) else {}
ring = check.ring
# Measured on the street map and in photographs, not taken from houses.py (README.md, "How the sizes were found"): corners of the outline on the map (its line runs on the ledges, .4 m before the wall),
# height of the ledge over the two tall storeys, of the main ledge, of the ledge of the higher middle, of the top of the dome
MAP = {'VillageCorner': [(-43.24, 0.), (43.24, 0.), (50.52, 9.54), (50.58, 29.35), (41.27, 36.73), (25.63, 36.67), (25.33, 22.01), (-26.4, 21.87), (-26.55, 34.87), (-45.57, 34.79), (-51.85, 26.6), (-51.13, 7.78)],
    'VillageCourt': [(-37.93, 0.), (37.93, 0.), (37.7, 56.01), (15.51, 56.02), (15.65, 21.21), (-16.66, 21.21), (-16.79, 54.36), (-38.15, 54.36)], 'VillageTower': [(-19.69, 0.), (19.69, 0.), (19.69, 25.84), (-19.69, 25.84)]}
HIGH = {'VillageCorner': (9., 37.4, 40.95), 'VillageCourt': (9., 40.95, 44.5), 'VillageTower': (9., 58.7, 58.7)}
PLAIN = {'VillageCorner': [(29., 32., -.39), (29., 32., -.39), (8., 13., -.39)], 'VillageCourt': [(19.6, 24., -.39), (19.6, 24., -.39), (5., 11., -1.29)], 'VillageTower': [(14., 18.8, -.39)]*3}
OFF = {'VillageCorner': 1.6, 'VillageCourt': 1.45, 'VillageTower': .75}          # the two ends of a house differ by that much on the map, the model has both alike


def known(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; wall, pane, stone = of('HeroPlaster', 'HeroStone'), of('HeroPane'), of('HeroStone'); w = wall[(wall[:, 2] > 9.5) & (wall[:, 2] < 34)]; far = [np.hypot(w[:, 0] - x, w[:, 1] + .4 - y).min() for x, y in MAP[NAME]]
    say(max(far) < OFF[NAME], f'{len(far)} corners within {max(far):.2f} m of the street map (at most {OFF[NAME]})')
    # what stands out furthest on a plain stretch of the front is the ledge: its lowest and its highest corner give its height
    for what, z, (x0, x1, y) in zip(('ledge over the shops', 'main ledge', 'ledge of the middle'), HIGH[NAME], PLAIN[NAME]):
        low = z < 20; q = stone[(stone[:, 0] > x0) & (stone[:, 0] < x1) & (stone[:, 1] < y + (.12 if low else 0.)) & (stone[:, 1] > y - .6) & ((stone[:, 2] > 7.5) & (stone[:, 2] < 14.) if low else stone[:, 2] > 25.)]; lo, hi = (q[:, 2].min(), q[:, 2].max()) if len(q) else (0., 0.)
        say(len(q) > 3 and abs((lo + hi)/2 - z) < .20 and hi - lo < .6, f'{what} from {lo:.2f} to {hi:.2f} m, on the photographs {z:.2f}')
    top = {'VillageCorner': 8, 'VillageCourt': 9, 'VillageTower': 14}[NAME]; rows = [int(((pane[:, 2] > 9.6 + 3.55*i) & (pane[:, 2] < 12.0 + 3.55*i)).sum()) for i in range(top)]; say(min(rows) > 400, f'panes in all {top} storeys over the shops, fewest corners in one: {min(rows)} (more than 400)')
    d = of('HeroRoof'); d = d[d[:, 2] > HIGH[NAME][2] + 6]; say(len(d) > 100 and abs(d[:, 0].mean()) < .1, f'the dome stands over the middle ({d[:, 0].mean():.2f}), its spike ends at {d[:, 2].max():.1f} m'); say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m')


STREET = lambda *rows: [(x, y, 1.6) for xs, ys in rows for x in xs for y in ys]
WHICH = {
    'VillageCorner': (ring(125, 1.6, y=18) + ring(95, 1.6, shift=.13, y=18) + ring(150, 75., 12, .2, y=18) + STREET((range(-60, 64, 12), (-14., -30.)), ((-18., -6., 6., 18.), (30., 45.)), ((-62., 62.), (10., 24.))) + [(x, y, 45.) for x in (-40., 40.) for y in (-25., 60.)], ((-50., .3, .3), (50., 36., 46.))),
    'VillageCourt': (ring(125, 1.6, y=27) + ring(95, 1.6, shift=.13, y=27) + ring(150, 75., 12, .2, y=27) + STREET((range(-48, 52, 12), (-12., -28.)), ((-10., 0., 10.), (26., 40., 58.)), ((-50., 50.), (6., 22., 40.))) + [(x, y, 48.) for x in (-40., 40.) for y in (-25., 80.)], ((-37., .3, .3), (37., 54., 49.))),
    'VillageTower': (ring(100, 1.6, y=13) + ring(70, 1.6, shift=.13, y=13) + ring(150, 90., 12, .2, y=13) + STREET((range(-30, 34, 12), (-10., -26., 38., 52.)), ((-32., 32.), (2., 13., 24.))) + [(x, y, 66.) for x in (-28., 28.) for y in (-20., 45.)], ((-19., .3, .3), (19., 24.7, 64.)))}
HEIGHTS = {'all heights': (-1e9, 1e9), 'shops, 1 to 3 m': (1., 3.), 'storeys, 12 to 17 m': (12., 17.), 'over 36 m': (36., 1e9), 'dome': ({'VillageCorner': 48., 'VillageCourt': 51.5, 'VillageTower': 66.}[NAME], 1e9)}

if __name__ == '__main__': eyes, box = WHICH[NAME]; check.main(LINES, HEIGHTS, eyes, box, solid=('HeroPlaster', 'HeroStone', 'HeroRoof'), more=known, hull_slack=1.3)
