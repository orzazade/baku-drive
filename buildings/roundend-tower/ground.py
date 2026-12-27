"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-176.7, 386.8, -13.6], 161.5, 'RoundendTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-18.0, 1.8), (-18.2, -3.0), (-16.4, -8.8), (-13.1, -13.5), (-8.1, -16.9), (17.0, -8.4), (18.2, -4.3), (17.7, 2.6), (15.6, 8.6), (12.8, 12.3), (7.4, 17.0), (-15.3, 9.4))]
    d[NAME] = dict(at=AT, turn=TURN, height='43.4', levels="14", ways=[387087653], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see roundend-tower/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[134, 130, 122])
plot.write(NAME, here, [('plaza', 'pavement round the round end', pav, [(-12.4, -13.7), (-12.4, -14.7), (13.4, -14.7), (16., -13.), (19.4, -8.4), (20.6, -3.), (20.6, 3.2), (19.4, 9.6), (15.4, 15.6), (13.1, 13.4), (16.7, 8.5), (18.3, 3.1), (18.3, -2.9), (16.7, -7.4), (13.3, -12.5), (11.56, -13.7)])], [])
