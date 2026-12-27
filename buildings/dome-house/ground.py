"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [5097.7, 4863.8, 24.2], 147.5, 'DomeHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-18.5, 1.9), (-6.0, -17.5), (18.5, -1.9), (6.0, 17.5))]
    d[NAME] = dict(at=AT, turn=TURN, height='11.2', levels="3", ways=[366730305], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see dome-house/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 147, 141])
areas = [('asphalt', 'yard before the gates', {}, [(-15.5, -24.), (15.5, -24.), (15.5, -11.4), (-15.5, -11.4)]), ('lawn', 'strip on the right', {}, [(15.6, -24.), (18.6, -24.), (18.6, 11.), (15.6, 11.)]), ('lawn', 'strip on the left', {}, [(-18.6, -24.), (-15.6, -24.), (-15.6, 11.), (-18.6, 11.)])]
plot.write(NAME, here, areas, [('cypress', x, y) for x in (-17.1, 17.1) for y in (-21., -15., -8., 0., 8.)])
