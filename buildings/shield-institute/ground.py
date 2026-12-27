"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-2965.4, 3636.0, 106.7], -7.0, 'ShieldInstitute'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-37.9, -2.2), (-29.6, -6.4), (-22.3, -8.4), (-16.8, -9.7), (-11.6, -10.5), (-11.6, -14.9), (-2.1, -14.9), (-2.0, -10.2), (4.5, -8.8), (11.4, -6.0), (37.4, 7.1), (31.2, 18.4), (18.9, 12.4), (9.9, 7.8), (2.8, 5.8), (2.4, 7.3), (1.1, 9.6), (-0.5, 10.9), (-3.4, 12.0), (-7.1, 11.4), (-10.0, 9.3), (-11.7, 6.3), (-11.7, 3.3), (-17.3, 3.7), (-25.0, 6.2), (-31.7, 9.4)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='39.4', levels="10", ways=[278969022], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see shield-institute/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[148, 144, 136])
plot.write(NAME, here, [('plaza', 'yard along the bent front', pav, [(-29., -5.), (-18., -9.8), (-13.6, -11.), (-13.6, -17.6), (-1., -19.), (-1., -12.2), (11., -10.), (35., -1.), (35., -4.8), (11., -14.), (2., -21.5), (-16.5, -20.5), (-31., -9.)])], [('plane', 8., -19.), ('plane', 15., -16.5), ('plane', 22., -14.), ('plane', 29., -11.), ('plane', -21., -15.)])
