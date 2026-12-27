"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-4748.4, 2186.4, 157.7], -92.3, 'RingCorner'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-20.7, 27.0), (-17.7, -44.9), (0.6, -30.4), (-1.5, 8.8), (19.9, 10.1), (19.1, 29.4)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='59.1', levels="17", ways=[375701332], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see ring-corner/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='asphalt', rgb=[96, 95, 92])
plot.write(NAME, here, [('plaza', 'yard in the corner of the flats', pav, [(-29., -6.), (8.6, -6.), (8.6, .5), (-29., .5)])], [('tree', -24., -8.5), ('plane', -8., -9.), ('plane', 3., -14.)])
