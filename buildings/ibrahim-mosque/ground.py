"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-677.7, -593.2, -12.3], -1.0, 'IbrahimMosque'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-5.5, -2.5), (5.5, -2.5), (5.5, 2.5), (-5.5, 2.5)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='4.8', levels="1", ways=[-600244], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see ibrahim-mosque/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[128, 122, 114])
plot.write(NAME, here, [('plaza', 'pavement before the mosque', pav, [(-5.5, -2.6), (-5.5, -4.6), (5.5, -4.6), (5.5, -2.6)])], [])
