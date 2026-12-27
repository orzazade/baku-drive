"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-419.4, 1854.8, 25.6], 73.6, 'BrickPair'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-28.2, 43.6), (-16.9, 3.5), (6.4, 10.1), (2.8, 22.7), (-4.7, 20.6), (-6.7, 28.0), (8.2, 32.2), (2.6, 52.2)), ((12.4, -4.6), (-12.1, -12.0), (-0.1, -51.3), (32.4, -41.5), (27.2, -24.3), (12.7, -28.7), (10.1, -20.2), (16.6, -18.2)))]
    d[NAME] = dict(at=AT, turn=TURN, height='50.8', levels="16", ways=[382238774,382238773], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see brick-pair/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[128, 124, 116])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-49.8, -15.0), (-49.8, -19.2), (49.8, -19.2), (49.8, -11.5), (45.5, -15.0), (8., -15.), (8., -14.7), (-8., -14.7), (-8., -15.)])], [])
