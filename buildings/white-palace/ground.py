"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1635.6, 1931.2, 62.7], -102.8, 'WhitePalace'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-41.6, 26.2), (-26.3, -40.9), (41.7, -25.5), (26.6, 40.8), (-23.5, 29.5), (-20.3, 15.5), (14.2, 23.3), (23.1, -15.8), (-14.3, -24.3), (-26.5, 29.6))]
    d[NAME] = dict(at=AT, turn=TURN, height='35.4', levels="11", ways=[1068315063], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see white-palace/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='granite', rgb=[172, 166, 156])
plot.write(NAME, here, [('plaza', 'pavement before the front', pav, [(-34.2, -34.9), (-34.2, -41.), (34.2, -41.), (34.2, -34.9)])], [('plane', x, -40.) for x in (-29., -21.5, -14., 14., 21.5, 29.)])
