"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [407.9, 1229.6, -2.0], -18.0, 'SquareRow'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-29.8, -16.9), (34.2, 3.9), (29.8, 17.0), (-34.1, -4.3)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='16.4', levels="4", ways=[419643267], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see square-row/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[142, 140, 138])
plot.write(NAME, here, [('plaza', 'pavement along the house', pav, [(-33.6, -9.4), (33.7, -9.4), (33.7, -6.9), (-33.6, -6.9)]), ('lawn', 'lawn before the house, west', {}, [(-31., -13.6), (-3., -13.6), (-3., -9.6), (-31., -9.6)]), ('lawn', 'lawn before the house, east', {}, [(5., -17.), (32., -14.5), (32., -9.6), (5., -9.6)])], [('cone', 3.5, -12.5), ('cone', 6.5, -13.5), ('plane', -6., -12.), ('oleander', -29., -11.5), ('tree', 12., -13.), ('tree', 19., -12.5), ('tree', -19., -11.6), ('tree', 26., -12.)])
