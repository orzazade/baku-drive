"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1608.0, 1681.0, 50.8], -70.0, 'LoggiaHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((4.5, 30.5), (-16.1, -26.2), (-4.5, -30.4), (-3.3, -27.3), (3.9, -7.4), (16.1, 26.3)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='22.0', levels="7", ways=[148789256], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see loggia-house/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[146, 142, 134])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-30.2, -4.1), (-30.2, -11.5), (30.2, -11.5), (30.2, -4.1)])], [('plane', -21., -10.2), ('plane', -13.5, -10.4), ('plane', -6.5, -10.2)])
