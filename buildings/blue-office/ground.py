"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1664.2, 1570.6, 54.7], -5.4, 'BlueOffice'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-15.3, -10.3), (16.9, -7.3), (15.2, 10.3), (11.0, 9.9), (6.5, 9.5), (7.0, 3.9), (-7.2, 2.5), (-7.8, 8.5), (-17.0, 7.6)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='55.0', levels="17", ways=[211266568], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see blue-office/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 146, 138])
plot.write(NAME, here, [('plaza', 'pavement before the steps', pav, [(-19.5, -12.6), (-19.5, -18.5), (19.5, -18.5), (19.5, 6.), (16.8, 6.), (16.8, -12.6)])], [('plane', 22., -13.), ('plane', 22.5, -4.5), ('plane', 22., 4.)])
