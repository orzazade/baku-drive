"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-3071.7, 3679.7, 115.7], -61.2, 'CreamWings'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((10.2, -29.6), (30.5, 7.3), (12.2, 17.3), (1.9, -1.4), (-20.5, 10.9), (-28.5, -3.5), (-5.8, -15.9), (-7.9, -19.7)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='21.7', levels="5", ways=[252283693], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see cream-wings/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 146, 138])
plot.write(NAME, here, [('plaza', 'yard behind the fence', pav, [(-21., -33.), (21., -33.), (21., -30.6), (-21., -30.6)]), ('plaza', 'terrace before the house', pav, [(-21., -26.), (21., -26.), (21., -22.4), (-21., -22.4)])], [('cypress', -10.5, -31.8), ('tree', -5.2, -31.8), ('tree', 4., -31.8), ('tree', 9., -31.8), ('cypress', 17., -31.8)])
