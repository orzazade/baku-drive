"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [411.9, 4166.4, 37.4], -17.2, 'GreenCurtain'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-10.3, -2.3), (-7.2, -12.2), (12.8, -6.0), (7.2, 12.2), (-12.9, 6.0)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='54.6', levels="16", ways=[407723342], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see green-curtain/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[150, 148, 144])
plot.write(NAME, here, [('plaza', 'forecourt of the office tower', pav, [(-15.5, -14.6), (12.5, -14.6), (12.5, -9.6), (-15.5, -9.6)])], [('cone', 14., float(y)) for y in (-8., -3., 2., 7.)])
