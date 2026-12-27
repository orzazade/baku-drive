"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-875.5, 447.4, -4.3], -108.3, 'TwinGates'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((23.8, -69.1), (39.7, -63.9), (25.7, -21.4), (6.5, 36.7), (-6.1, 74.8), (-21.8, 69.7), (-39.7, 63.8), (-34.9, 49.2), (-17.2, 55.0), (-9.8, 32.6), (9.7, -26.4), (10.2, -28.1)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='19.6', levels="5", ways=[222090628], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see twin-gates/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[128, 124, 116])
plot.write(NAME, here, [('plaza', f'pavement on the avenue, part {i + 1}', pav, [(a, -17.7), (a, -25.), (c, -25.), (c, -17.7)]) for i, (a, c) in enumerate(((-73., -31.), (-25.4, 30.8), (36.2, 73.)))], [('plane', x, -23.6) for x in (-66., -56., -46., -36., -18., -8., 2., 12., 22., 42., 52., 62.)])
