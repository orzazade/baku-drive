"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1578.9, 1620.9, 47.7], 110.3, 'AvenueArcades'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-6.1, -33.7), (17.3, 29.5), (6.1, 33.6), (-17.3, -29.5)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='19.2', levels="5", ways=[203436913], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see avenue-arcades/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[140, 136, 128])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-33.6, -6.), (-33.6, -8.9), (33.6, -8.9), (33.6, -6.)]), ('lawn', 'strip with hedges', {}, [(-31., -7.9), (-31., -8.8), (31., -8.8), (31., -7.9)])], [('plane', x, -8.4) for x in (-24., -13., -2., 9., 20.)])
