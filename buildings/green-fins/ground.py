"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-643.3, 3201.9, 40.5], 163.55, 'GreenFins'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-33.5, 11.5), (-21.7, -27.9), (33.5, -11.6), (21.7, 27.8)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='38', levels="11", ways=[1203545660], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see green-fins/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[132, 118, 106])
plot.write(NAME, here, [('plaza', 'pavement before the tower', pav, [(-28.8, -21.4), (28.8, -21.4), (28.8, -14.4), (-28.8, -14.4)])], [])
