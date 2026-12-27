"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [247.2, 608.3, -12.1], 154.0, 'MayHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-3.7, -24.8), (-17.4, 5.7), (-21.0, 13.4), (3.2, 25.2), (8.1, 14.3), (21.4, -13.9))]
    d[NAME] = dict(at=AT, turn=TURN, height='17.0', levels="3", ways=[206867496], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see may-house/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[158, 150, 136])
plot.write(NAME, here, [('plaza', 'pavement of 28 May street', pav, [(-13.5, -24.7), (13.5, -24.7), (13.5, -21.32), (-13.5, -21.32)])], [])
