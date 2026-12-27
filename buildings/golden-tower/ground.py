"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1561.4, 1520.5, 39.6], 73.8, 'GoldenTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-16.8, 6.8), (-20.6, -2.1), (-16.1, -12.7), (-9.3, -15.1), (17.8, -7.3), (20.5, 2.6), (18.0, 10.5), (11.7, 15.1))]
    d[NAME] = dict(at=AT, turn=TURN, height='62.3', levels="18", ways=[203436923], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see golden-tower/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[176, 160, 128])
plot.write(NAME, here, [('plaza', 'terrace before the base', pav, [(-19.4, -33.), (-11.4, -37.3), (-2.4, -38.4), (2.4, -38.4), (11.4, -37.3), (19.4, -33.), (19.4, -12.), (17.7, -12.), (17.2, -23.1), (15.3, -28.1), (11.3, -31.7), (0., -33.7), (-11.3, -31.7), (-15.3, -28.1), (-17.2, -23.1), (-17.7, -12.), (-19.4, -12.)])], [])
