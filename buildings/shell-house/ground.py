"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-685.5, 56.1, -12.5], 70.9, 'ShellHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((0.4, -29.4), (8.8, -26.5), (5.6, -17.3), (14.7, -14.2), (-0.3, 29.3), (-17.8, 23.3)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='20.5', levels="6", ways=[222090623], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see shell-house/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[134, 130, 122])
plot.write(NAME, here, [('plaza', 'pavement before the front', pav, [(-27.8, -9.6), (-27.8, -16.2), (28.4, -16.2), (28.4, -9.3), (13., -9.3)])], [('plane', -22., -15.2), ('plane', -14., -15.3), ('plane', -6., -15.2), ('plane', 2., -15.3), ('plane', 10., -15.2), ('plane', 18., -15.3)])
