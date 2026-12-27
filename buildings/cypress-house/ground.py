"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-610.9, 1933.0, 31.5], 73.9, 'CypressHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-11.3, 14.6), (-1.8, -18.4), (11.3, -14.7), (1.8, 18.3)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='15.9', levels="4", ways=[382238763], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see cypress-house/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[140, 136, 128])
plot.write(NAME, here, [('plaza', 'pavement on both streets', pav, [(-17.2, -6.9), (-17.2, 6.9), (-20.4, 6.9), (-20.4, -10.2), (17.2, -10.2), (17.2, -6.9)]), ('lawn', 'strip with the cypresses', {}, [(-12.5, -9.1), (-12.5, -10.1), (17., -10.1), (17., -9.1)])], [('cypress', x, -9.6) for x in (-11.5, -9.4, -7.2, -5., -2.8, -.5, 1.8, 4., 6.2, 8.5, 10.8, 13., 15.2)])
