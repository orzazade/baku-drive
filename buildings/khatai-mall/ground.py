"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [1567.6, 2237.1, -8.8], 132.8, 'KhataiMall'; f = os.path.join(up, 'first-outlines.json')
Q = [(x*cos(radians(TURN)) + y*sin(radians(TURN)), y*cos(radians(TURN)) - x*sin(radians(TURN))) for x, y in ((-21.3, -10.9), (22.7, -10.9), (38.8, -12.1), (66.2, -12.1), (66.4, 47.2), (25.2, 47.0), (25.2, 13.), (14.6, 23.), (14.6, 54.4), (-34.9, 54.4), (-34.9, 23.), (-21.3, 13.))]
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in Q]
    d[NAME] = dict(at=AT, turn=TURN, height='52.0', levels="15", ways=[392507971, 392508008, 392508009, 392507966, 392507970, 392507975, 392507982, 392507959, 392507963, 392507968, 392507973], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see khatai-mall/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 147, 141])
areas = [('plaza', 'pavement on the avenue', pav, [(-24., -18.), (68., -18.), (68., -10.8), (-24., -10.8)]), ('plaza', 'passage between the towers', pav, [(-21., 12.9), (25.3, 12.9), (25.3, 23.2), (-21., 23.2)])]
plot.write(NAME, here, areas, [('acacia', x, -17.) for x in (-18., -4., 10., 44., 58.)])
