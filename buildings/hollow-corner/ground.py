"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1571.5, 1578.6, 47.6], -17.2, 'HollowCorner'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-26.2, 11.2), (-31.9, -4.8), (-26.3, -8.7), (-22.0, -15.7), (31.9, 1.0), (26.9, 15.8), (16.5, 13.1), (16.7, 10.8), (12.8, 9.9), (12.9, 8.4), (-8.6, 1.5), (-9.0, 2.6), (-13.5, 0.7), (-14.8, 1.9), (-13.2, 6.4))]
    d[NAME] = dict(at=AT, turn=TURN, height='22.0', levels="6", ways=[203436906], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see hollow-corner/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[142, 138, 130])
plot.write(NAME, here, [('plaza', 'pavement at the corner', pav, [(-31.9, 4.9), (-36.4, 2.2), (-37., -4.), (-34., -12.5), (-25.7, -13.6), (30.7, -13.6), (30.7, -8.6), (-25.7, -8.6), (-27.4, -1.6)])], [('tree', x, -12.4) for x in (-10., -3.5, 3., 9.5, 16., 22.5)])
