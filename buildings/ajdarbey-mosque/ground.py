"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-389.1, 1773.0, 29.7], 95.1, 'AjdarbeyMosque'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-18.2, 8.1), (-20.5, -17.8), (-7.9, -18.8), (-9.6, -35.4), (19.6, -24.7), (25.0, 22.3), (21.5, 33.1), (-4.0, 25.9), (-6.0, 7.3))]
    d[NAME] = dict(at=AT, turn=TURN, height='13', levels='2', ways=[382238776, 382238762], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see ajdarbey-mosque/README.md', lines={'0': [line]}, box=[[-35.6, -33.0, -3.5], [40.1, 23.4, 27.6]])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[158, 153, 146]); yard = dict(paving='slab', rgb=[176, 164, 140])
areas = [('plaza', 'pavement along the street', pav, [(-15., -35.2), (40.6, -15.9), (39.9, -13.6), (-13.8, -32.5)]), ('plaza', 'court before the mosque', yard, [(-13.2, -31.8), (27., -16.6), (22.8, -6.), (-25., -6.)]), ('lawn', 'bed between wall and mosque', {}, [(3., -24.8), (22., -18.2), (17.5, -18.5), (3., -18.6)]), ('asphalt', 'drive on the south side', {}, [(40.6, -13.6), (42.6, -12.4), (28., 21.), (23.2, 21.8)])]
plot.write(NAME, here, areas, [('pine', 6., -21.6), ('bush', 10., -20.6), ('plane', 14., -19.9)])
