"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [1841.3, 4379.9, 25.2], 57.9, 'MintHall'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((16.9, 27.3), (-1.3, 16.9), (-5.3, 19.7), (-7.5, 20.3), (-12.8, 19.9), (-15.4, 18.2), (-17.3, 11.5), (-17.0, 6.9), (-14.9, 3.1), (-12.2, -1.4), (-6.8, -10.0), (-2.9, -16.0), (0.9, -21.6), (6.3, -24.1), (10.5, -23.9), (15.2, -20.7), (16.1, -14.3), (14.3, -11.2), (33.0, -0.5)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='19.5', levels="5", ways=[447093322], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see mint-hall/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[158, 150, 138])
plot.write(NAME, here, [('plaza', 'pavement before the hall', pav, [(-24., -21.5), (26., -21.5), (26., -11.6), (22., -9.), (-22., -9.), (-24., -10.)])], [])
