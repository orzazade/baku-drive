"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-597.9, 3222.0, 39.6], 163.9, 'HospitalTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-11.8, -17.4), (18.9, -8.9), (16.1, 2.3), (13.4, 7.6), (9.4, 11.2), (6.0, 13.0), (0.4, 13.6), (-6.5, 12.5), (-19.3, 8.8)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='40.6', levels="11", ways=[304127235], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see hospital-tower/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 146, 138])
plot.write(NAME, here, [('plaza', 'pavement round the tower', pav, [(-16.4, 13.8), (-23., 13.8), (-23., -8.), (-19., -15.5), (16.1, -15.8), (16.1, -13.9), (2.7, -13.9), (-4.2, -13.1), (-9.5, -11.), (-12.4, -8.3), (-15.1, -3.7), (-16.3, 2.2)])], [('bush', -19.5, -6.), ('bush', -17.2, -9.6), ('bush', -14.2, -12.2)])
