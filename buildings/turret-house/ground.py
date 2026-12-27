"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-141.0, -132.9, -14.8], -36.1, 'TurretHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-17.8, -3.5), (-8.2, -16.0), (17.8, 3.0), (8.2, 16.0), (-3.0, 7.6), (-9.8, 2.6)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='21.5', levels="5", ways=[467246409], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see turret-house/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='granite', rgb=[92, 90, 88])
plot.write(NAME, here, [('plaza', 'pavement round the front', pav, [(-16.4, -8.3), (-16.4, -14.5), (19.4, -14.5), (19.4, 7.9), (16.4, 7.9), (16.4, -8.3)])], [('oleander', -10., -12.4), ('tree', -3., -12.6), ('tree', 4., -12.6), ('tree', 11., -12.5)])
