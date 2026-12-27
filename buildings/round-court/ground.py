"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [247.7, 5195.1, 39.4], -88.7, 'RoundCourt'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((15.2, 22.8), (12.7, -40.8), (22.5, -41.2), (27.7, -40.5), (31.0, -38.6), (31.7, -33.5), (33.2, 25.8), (33.2, 31.1), (31.3, 35.8), (27.7, 39.1), (23.0, 41.3), (18.3, 41.6), (-26.8, 30.1), (-32.0, 28.3), (-34.3, 26.7), (-37.1, 22.9), (-38.8, 18.1), (-30.2, -31.3), (-28.8, -35.4), (-26.1, -38.4), (-22.6, -39.6), (-10.2, -37.4), (-20.6, 14.0)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='49.0', levels="14", ways=[300203715], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see round-court/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[156, 150, 138])
plot.write(NAME, here, [('plaza', 'pavement of the avenue before the house', pav, [(-40., -37.), (34., -37.), (34., -29.), (26.5, -31.4), (-32.9, -31.4), (-40., -28.)])], [])
