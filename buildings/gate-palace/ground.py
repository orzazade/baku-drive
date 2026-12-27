"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [2812.8, 3171.9, 19.3], 141.9, 'GatePalace'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-32.0, -44.3), (-19.7, -34.7), (-22.0, -31.8), (-31.4, -19.9), (-1.8, 3.3), (25.6, 24.7), (41.0, 5.3), (54.4, 15.8), (31.6, 44.7), (26.2, 40.5), (22.8, 44.8), (-12.0, 17.5), (-49.6, -12.0), (-45.1, -17.6), (-50.0, -21.5), (-34.8, -40.8)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='28.6', levels="8", ways=[1063722180], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see gate-palace/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 146, 138])
plot.write(NAME, here, [('plaza', 'pavement before the shops, west of the gate', pav, [(-45.6, -21.2), (-52.6, -15.7), (-52.6, -25.4), (-4., -25.4), (-4., -21.2)]), ('plaza', 'pavement before the shops, east of the gate', pav, [(4.8, -21.2), (4.8, -25.4), (52.6, -25.4), (52.6, -14.), (46.4, -14.), (46.4, -21.2)])], [('cypress', x, -24.6) for x in (-42., -34., -26., -18., -10., 10., 18., 26., 34., 42.)])
