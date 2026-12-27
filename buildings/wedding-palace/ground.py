"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-3078.0, 3912.5, 115.7], -114.6, 'WeddingPalace'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-8.9, -17.1), (18.7, -4.6), (8.9, 17.0), (-18.8, 4.5)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='15.6', levels="4", ways=[170078074], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see wedding-palace/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 146, 138])
plot.write(NAME, here, [('plaza', 'yard before the house', pav, [(-11.6, -14.), (-11.6, -21.), (11.8, -21.), (11.8, -14.)])], [('pine', -5., -19.5), ('cypress', 9.6, -18.5), ('cypress', 6.8, -19.5), ('cypress', -14.5, -14.)])
