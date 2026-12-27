"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [1386.2, 2500.6, -4.2], 312.4, 'SalmonRow'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((10.3, 59.4), (-19.7, 26.4), (-5.5, 13.6), (9.6, 30.3), (22.5, 18.8), (19.0, 15.0), (-70.7, -83.8), (-54.2, -98.7), (34.5, -1.1), (53.8, 20.2)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='47.9', levels="16", ways=[392507986], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see salmon-row/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[146, 140, 132])
plot.write(NAME, here, [('plaza', 'pavement before the arcade', pav, [(-109.5, -31.), (51.2, -31.), (51.2, -21.), (46., -26.), (-109.5, -26.)])], [])
