"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1087.6, 1889.8, 31.6], 163.8, 'BlueBay'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((7.7, 18.1), (-17.2, 10.9), (-8.5, -18.1), (17.1, -10.7), (7.4, -6.2), (2.6, 9.8)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='16.6', levels="4", ways=[282647521], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see blue-bay/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[128, 124, 118])
plot.write(NAME, here, [('plaza', 'pavement before the house', pav, [(-12.4, -15.3), (-12.4, -20.5), (13.4, -20.5), (13.4, -15.3)])], [])
