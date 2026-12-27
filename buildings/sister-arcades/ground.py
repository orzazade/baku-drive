"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1463.9, 1806.9, 45.7], 164.6, 'SisterArcades'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-29.6, -13.8), (32.5, 3.3), (30.1, 12.2), (29.6, 13.8), (-32.6, -3.4)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='19.2', levels="5", ways=[203548022], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see sister-arcades/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[140, 136, 128])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-32.2, -5.5), (-32.2, -9.6), (32.2, -9.6), (32.2, -5.5)])], [('plane', x, -9.) for x in (-26., -17., -8., 1., 10., 19., 28.)])
