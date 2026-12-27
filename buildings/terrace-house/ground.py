"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1385.7, 1825.1, 41.7], 165.0, 'TerraceHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-5.2, -8.7), (9.0, -4.9), (5.3, 8.7), (-8.9, 4.9)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='23.0', levels="8", ways=[203548018], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see terrace-house/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[140, 136, 128])
plot.write(NAME, here, [('plaza', 'pavement under the terrace wall', pav, [(-13.6, 9.), (-15.6, 9.), (-15.6, -8.), (-13.4, -12.9), (7.3, -12.9), (7.3, -11.1), (-9.5, -11.1), (-13.6, -7.)])], [])
