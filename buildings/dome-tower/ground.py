"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-580.3, 217.1, -9.3], -18.7, 'DomeTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-14.8, -24.1), (21.3, -11.9), (9.0, 24.2), (-0.3, 21.0), (2.6, 12.7), (-3.6, 10.5), (-0.6, 1.7), (-21.2, -5.3)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='35.1', levels="12", ways=[153876681], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see dome-tower/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='granite', rgb=[118, 114, 108])
plot.write(NAME, here, [('plaza', 'pavement on both streets', pav, [(-21.8, -18.3), (-21.8, -22.4), (20.8, -22.4), (20.8, 20.), (16.7, 20.), (16.7, -14.), (15.8, -17.5), (12.5, -18.9), (8., -18.3)])], [('plane', -15., -21.4), ('plane', -5., -21.4), ('plane', 4., -21.4)])
