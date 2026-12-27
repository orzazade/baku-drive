"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [747.7, 1700.8, 8.6], 44.0, 'BowedTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-20.0, 5.3), (6.0, -19.8), (20.1, -5.3), (-6.0, 19.8))]
    d[NAME] = dict(at=AT, turn=TURN, height='41.1', levels="14", ways=[384858662], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see bowed-tower/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[128, 124, 118])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-14.6, -10.2), (-14.6, -13.6), (-19., -11.), (-22.6, -6.), (-23.4, 0.), (-22.6, 6.), (-19., 11.), (-14.6, 13.6), (-14.6, 10.2), (-17.2, 5.5), (-18.1, 0.), (-17.2, -5.5)])], [('tree', -25., -5.), ('tree', -25.2, 1.5), ('tree', -24.6, 8.)])
