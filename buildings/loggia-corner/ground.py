"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-563.2, -595.1, -24.3], -43.9, 'LoggiaCorner'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-21.0, 13.5), (-31.4, 3.5), (2.4, -31.5), (31.5, -3.6), (20.7, 7.5), (2.1, -10.4)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='23.5', levels="6", ways=[152191287], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see loggia-corner/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[120, 118, 114])
plot.write(NAME, here, [('plaza', 'pavement on the avenue', pav, [(-20.1, -24.4), (-23., -24.4), (-23., -31.), (20.1, -31.), (20.1, -24.4)]), ('lawn', 'strip with trees', {}, [(-16., -29.4), (-16., -30.9), (18., -30.9), (18., -29.4)])], [('pine', x, -30.2) for x in (-12., -4., 4., 12.)])
