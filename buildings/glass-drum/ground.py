"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1598.4, 1740.8, 50.7], -69.7, 'GlassDrum'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-35.4, -15.4), (-16.7, -22.5), (-14.7, -17.6), (-11.6, -9.1), (-7.3, -13.4), (0.1, -15.2), (3.6, -14.1), (7.8, -13.0), (11.3, -10.9), (14.0, -7.0), (15.2, -3.2), (15.3, 0.2), (15.0, 4.4), (13.7, 8.0), (8.3, 12.9), (1.8, 15.0), (-3.8, 14.6), (-0.8, 22.9), (1.0, 28.2), (-17.5, 34.4)), ((-3.8, 14.6), (1.8, 15.0), (8.3, 12.9), (13.7, 8.0), (18.0, 6.4), (21.1, 15.5), (-0.8, 22.9)), ((0.1, -15.2), (-7.3, -13.4), (-11.6, -9.1), (-14.7, -17.6), (7.3, -25.6), (10.3, -16.3), (3.6, -14.1)))]
    d[NAME] = dict(at=AT, turn=TURN, height='13.6', levels="3", ways=[377853525,377853530,377853531], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see glass-drum/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[142, 136, 128])
plot.write(NAME, here, [('plaza', 'pavement and steps before the shops', pav, [(-21.6, -14.5), (-21.6, -21.5), (21.8, -21.5), (21.8, -14.5)])], [])
