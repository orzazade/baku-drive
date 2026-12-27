"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [410.8, 590.7, -20.0], -24.3, 'ArchRow'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((60.1, 21.5), (56.3, 29.8), (-20.7, -5.0), (-24.4, 3.0), (-37.7, -3.0), (-32.3, -14.7), (-30.0, -20.1), (-16.7, -14.1), (-15.8, -16.1), (61.4, 18.8)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='20.8', levels="5", ways=[176916821], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see arch-row/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[158, 148, 128])
plot.write(NAME, here, [('plaza', 'pavement of Nizami street before the house', pav, [(-35.5, -18.6), (63.6, -18.6), (63.6, -8.2), (-21., -8.2), (-21., -6.), (-35.5, -6.)])], [('acacia', float(x), -17.6) for x in (-30, -18, -7, 5, 16, 28, 41, 53)])
