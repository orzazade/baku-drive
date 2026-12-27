"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-535.2, 228.4, -11.3], -19.1, 'TealTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-21.9, -0.6), (-17.8, -12.4), (-4.7, -7.9), (-3.5, -12.0), (11.2, -7.0), (17.8, -2.7), (21.9, 2.7), (18.7, 12.4), (13.4, 10.7), (-8.8, 3.6))]
    d[NAME] = dict(at=AT, turn=TURN, height='38.0', levels="12", ways=[384668009], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see teal-tower/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='granite', rgb=[122, 122, 124])
plot.write(NAME, here, [('plaza', 'pavement before the front', pav, [(-20.9, -5.9), (-20.9, -16.2), (22.5, -16.2), (22.5, -4.6), (21.6, -4.6), (15.9, -8.4), (2.6, -9.5), (2.6, -10.2), (-7.2, -10.2), (-7.2, -5.9)])], [('plane', 14., -15.), ('plane', 21., -14.5)])
