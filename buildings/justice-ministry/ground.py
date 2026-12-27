"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-2064.1, 536.2, 84.3], -5.5, 'JusticeMinistry'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((12.1, -16.1), (-20.9, -19.1), (-22.7, 5.1), (0.1, 7.2), (31.5, -1.7), (35.4, 8.1), (7.6, 18.3), (6.5, 13.5), (-0.4, 15.3), (-22.9, 12.9), (-24.1, 19.2), (-38.4, 17.6), (-33.4, -34.8), (23.5, -29.3), (29.7, -10.7), (16.5, -5.5))]
    d[NAME] = dict(at=AT, turn=TURN, height='16.5', levels="4", ways=[202512835], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see justice-ministry/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 147, 141])
areas = [('plaza', 'pavement before the front', pav, [(-38., -38.5), (24., -38.5), (24., -31.2), (-38., -31.2)]), ('lawn', 'bed right of the doors', {}, [(2.5, -36.4), (20., -36.4), (20., -32.4), (2.5, -32.4)]), ('lawn', 'bed left of the doors', {}, [(-36., -36.4), (-18.5, -36.4), (-18.5, -32.4), (-36., -32.4)])]
plot.write(NAME, here, areas, [('cypress', x, -34.) for x in (4.6, 10.4, 16.4, 19.2, -21.2, -26.6, -32.4)] + [('pine', x, -35.2) for x in (7.5, 13.4, -24., -29.5)])
