"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [1543.9, 2862.3, 9.5], 43.3, 'WhiteRibs'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-19.3, 3.2), (3.9, -18.7), (19.0, -2.9), (11.9, 3.9), (3.7, 11.6), (-4.2, 19.1)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='29.4', levels="9", ways=[403218598], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see white-ribs/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[142, 136, 128])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-16.2, -16.), (16.2, -16.), (16.2, -10.9), (-16.2, -10.9)])], [('pine', -13., -18.), ('pine', -8.5, -18.6), ('pine', -4., -18.2), ('cone', 20.5, -13.), ('cone', 21.5, -7.)])
