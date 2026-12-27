"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [1530.3, 4003.6, 25.1], 0, 'FanHall'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-12.2, -0.4), (-14.2, -3.8), (-9.1, -4.6), (-11.2, -8.3), (-6.5, -8.9), (-7.1, -12.6), (1.4, -14.5), (3.5, -11.7), (6.1, -11.0), (7.4, -9.6), (8.8, -6.9), (13.6, -5.1), (13.6, 3.4), (10.4, 3.4), (10.6, 7.5), (7.4, 7.1), (7.6, 12.3), (4.7, 11.6), (5.2, 17.2), (-0.4, 16.2), (-7.6, 12.6), (-13.7, 6.8), (-18.2, 0.1)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='17.5', levels="5", ways=[306880757], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see fan-hall/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[140, 136, 130])
plot.write(NAME, here, [('plaza', 'way to the door', pav, [(8.6, -7.4), (13.4, -5.6), (16., -13.), (11., -15.)])], [('pine', -21., -6.), ('pine', -18., -10.5), ('pine', -14.5, -14.5), ('pine', 16.5, 9.), ('pine', 13.5, 14.), ('pine', 10., 19.)])
