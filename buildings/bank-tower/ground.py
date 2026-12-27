"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [804.1, 1048.0, -16.1], 49.7, 'BankTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-17.2, 0.3), (-2.7, -16.8), (3.8, -17.6), (7.0, -16.4), (12.9, -13.6), (17.2, -4.7), (10.9, 12.5), (1.5, 17.5), (-10.6, 12.5), (-7.8, 5.1))]
    d[NAME] = dict(at=AT, turn=TURN, height='55.7', levels="16", ways=[385592318], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see bank-tower/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[140, 138, 134])
plot.write(NAME, here, [('plaza', 'pavement before the terrace', pav, [(-11.8, -20.5), (13., -20.5), (22.5, -14.5), (25., -4.), (21.6, 5.), (20.4, 4.6), (21.4, -3.), (19.4, -11.), (12.5, -15.6), (8., -16.05), (-11.8, -16.05)])], [])
