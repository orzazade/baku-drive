"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [3781.2, 6373.4, 32.1], 180.3, 'BlueBays'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-31.1, 10.1), (-31.3, -13.8), (22.9, -14.4), (23.1, 4.2), (8.1, 4.3), (8.2, 9.7)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='16', levels="5", ways=[686051613], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see blue-bays/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[150, 148, 144])
plot.write(NAME, here, [('plaza', 'pavement before the bays', pav, [(-23.1, -14.4), (31.2, -14.4), (31.2, -9.), (1.6, -9.), (-8.1, -6.), (-23.1, -4.3)])], [])
