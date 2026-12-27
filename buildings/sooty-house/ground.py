"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [924.9, 1646.2, -5.4], -46.7, 'SootyHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((19.9, 46.4), (-45.1, -22.5), (-19.8, -46.2), (45.2, 22.6), (35.2, 32.0), (-19.5, -26.1), (-24.9, -21.1), (29.9, 37.0)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='13.4', levels="3", ways=[384863338], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see sooty-house/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[118, 114, 108])
plot.write(NAME, here, [('plaza', 'pavement on both streets', pav, [(-47.3, -17.4), (-47.3, 17.4), (-49., 17.4), (-49., -21.6), (47.3, -21.6), (47.3, -17.4)])], [('plane', x, -20.6) for x in (-26., -13., -2., 11., 24., 37.)])
