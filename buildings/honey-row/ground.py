"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [2752.4, 3325.2, 20.2], 230.6, 'HoneyRow'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-19.4, 13.9), (9.8, -21.6), (19.3, -13.9), (-9.8, 21.6)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='14.4', levels="4", ways=[404630932], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see honey-row/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[146, 140, 130])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-22.95, -9.6), (22.95, -9.6), (22.95, -6.1), (-22.95, -6.1)])], [])
