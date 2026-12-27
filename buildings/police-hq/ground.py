"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [1694.2, 1880.3, -15.9], -99.6, 'PoliceHQ'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((20.7, -27.6), (10.5, 32.9), (-20.7, 27.7), (-18.0, 11.5), (-3.4, 14.0), (1.3, -13.8), (-13.9, -16.3), (-11.1, -32.9))]
    d[NAME] = dict(at=AT, turn=TURN, height='19.6', levels="5", ways=[373756005], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see police-hq/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 147, 141])
areas = [('plaza', 'way to the entrance', pav, [(-2.6, -26.6), (2.6, -26.6), (5.8, -20.6), (-5.8, -20.6)])]
areas += [('lawn', 'strip behind the fence ' + k, {}, q) for k, q in (('left', [(-30.4, -26.0), (-2.7, -26.0), (-6.5, -20.4), (-6.8, -16.2), (-30.4, -16.2)]), ('right', [(2.7, -26.0), (30.4, -26.0), (30.4, -16.2), (6.8, -16.2), (6.5, -20.4)]))]
plot.write(NAME, here, areas, [('cone', x, -23.2 + .5*(i % 2)) for i, x in enumerate((-28.5, -24.6, -20.8, -17., -13.2, -9.4, 9.4, 13.2, 17., 20.8, 24.6, 28.5))])
