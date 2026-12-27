"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-776.5, 94.4, -2.4], -109.0, 'GranitePalace'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-29.1, -0.0), (-22.7, -18.4), (-20.0, -26.4), (32.0, -8.6), (19.9, 26.4), (-32.1, 8.6)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='25.9', levels="6", ways=[5666982], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see granite-palace/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[158, 154, 146])
plot.write(NAME, here, [('plaza', 'pavement before the granite wall', pav, [(-20., -33.8), (-20., -42.), (22., -42.), (22., -33.8)]), ('plaza', 'yard behind the fence', pav, [(-23.4, -26.), (-18.8, -26.), (-18.8, 27.), (-23.4, 27.)])], [])
