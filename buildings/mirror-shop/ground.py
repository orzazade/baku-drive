"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-3457.3, 2733.4, 120.7], -97.3, 'MirrorShop'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-6.9, 8.1), (-4.6, -9.6), (6.9, -8.1), (4.6, 9.6)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='14.0', levels="3", ways=[378647271], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see mirror-shop/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 146, 138])
plot.write(NAME, here, [('plaza', 'pavement round the terrace', pav, [(-12.4, 5.8), (-12.4, -9.8), (9., -9.8), (9., -5.8), (-8.9, -5.8), (-8.9, 5.8)])], [('oleander', 5.4, -7.1), ('oleander', 7.6, -7.2), ('oleander', -6.2, -7.)])
