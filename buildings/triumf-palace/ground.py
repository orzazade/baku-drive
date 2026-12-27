"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [777.2, 1750.8, 2.6], 130.5, 'TriumfPalace'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-20.5, -3.6), (-0.3, -20.7), (20.5, 3.6), (0.3, 20.7))]
    d[NAME] = dict(at=AT, turn=TURN, height='61.0', levels="18", ways=[1211928757], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see triumf-palace/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[158, 153, 146])
areas = [('plaza', 'pavement on Tabriz street', pav, [(-17.5, -19.), (22., -19.), (22., -13.8), (-17.5, -13.8)]), ('plaza', 'pavement on Neymat Guliyev street', pav, [(16.6, -13.8), (22., -13.8), (22., 14.5), (16.6, 14.5)])]
plot.write(NAME, here, areas, [('palm', x, -17.6) for x in (-14., -6., 2., 10.)] + [('palm', 20.6, y) for y in (-6., 2., 10.)])
