"""Is AirportTerminal.glb good enough for the game? The checks are in kit/check.py, the numbers of the terminal here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <AirportTerminal.glb> [hit=<AirportTerminalHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as sh
HEIGHTS = {'all heights': (-1e9, 1e9)}; LINES = {'all heights': (-142.254, 147.344, -162.017, 180.727)}          # to the south the islands and hedges of the forecourt, before that the kerb at -101.48
EYES = check.ring(210, 1.7, 28, y=25) + check.ring(420, 90., 12, .2, y=25) + check.ring(260, 60., 14, .4, y=25) + [(-30, -104, 1.6), (10, -104, 1.6), (54, -104, 1.6), (-34, -87, 1.6), (55, -82, 1.6), (10, -79, 1.6), (-60, -90, 1.6), (30, -96, 1.6), (38, -84, 1.6), (-12, -80, 1.6), (-90, -82, 1.6), (105, -78, 1.6), (-88, -112, 1.6), (0, -120, 1.6), (112, -116, 1.6), (-110, -145, 1.6), (-130, -84, 1.6), (-120, 20, 1.6), (-70, 55, 1.6), (-60, 110, 1.6), (100, 10, 1.6), (70, 60, 1.6), (50, 110, 1.6), (0, 170, 1.6)]
# Read off the photographs with the solved cameras, not off the model: spot, how far off the nearest corner may be (README.md, "Shape")
KNOWN = {'middle of the great rooflight, west': (-24.9, -15.5, 31.4, 1.5), 'rooflight in the middle': (2., -1., 35.6, 1.2), 'rooflight at the north tip': (-1., 108.4, 21.6, 1.2), 'foot of the wavy canopy, west': (-6.3, -81.7, 0., .6), 'foot of the wavy canopy, east': (26.6, -80.9, 0., .6), 'east tip of the wavy canopy': (43.8, -75.5, 9., 1.5), 'end of the western arm, south corner': (-115.7, 31., 16.9, .5)}

# Upper edge of the glass as it was solved from the photographs, fixed here so that a change in shape.py shows: x, y, height
EDGES = {'front, middle': (2., -68.52, 21.07), 'west tip': (-142.02, -76.21, 17.44), 'east tip': (147.26, -68.98, 17.36), 'north tip': (-4.55, 154.57, 13.02), 'west side, highest': (-57.9, 18.01, 27.56)}


def shape(say, P, F, M, names, N):
    for k, (x, y, z, off) in KNOWN.items(): d = float(np.sqrt(((P - [x, y, z])**2).sum(1)).min()); say(d <= off, f'{k}: the model passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    e = sh.EDGE; s = np.arange(0, e.long, 7.); hall = np.unique(F[np.isin(M, [names.index(k) for k in ('HeroHallA', 'HeroHallB', 'HeroSide')])]); Q = P[hall]; far = []
    for p, z in zip(e.point(s), e.high(s)): far.append(np.sqrt(((Q - [*p, z - .53])**2).sum(1)).min())
    for k, (x, y, z) in EDGES.items(): near = Q[np.hypot(Q[:, 0] - x, Q[:, 1] - y) < 2.5]; h = float(near[:, 2].max()) + .53 if len(near) else -99.; say(abs(h - z) <= .4, f'edge of the glass, {k}: {h:.2f} m high, solved {z:.2f} (at most 0.4 off)')
    say(max(far) < 1.6, f'leaning glass: its upper corners lie at most {max(far):.2f} m from the solved edge (at most 1.6, half a pane and more)')
    d = max(np.abs(e.P.min(0) - sh.OUTLINE.min(0)).max(), np.abs(e.P.max(0) - sh.OUTLINE.max(0)).max()); say(d <= .05, f'widest line of the house: {d*100:.1f} cm from the outer lines in first-outlines.json (at most 5)')
    say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m, 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-140, -100, 0.), (146, 165, 34.)), solid=('HeroHallA', 'HeroHallB', 'HeroSide', 'HeroGlass', 'HeroRoof', 'HeroWhite', 'HeroPave', 'HeroFrame'), more=shape, hull_slack=.6)
