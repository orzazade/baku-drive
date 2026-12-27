"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [1427.7, 763.6, -25.9], -17.7, 'ArcadeTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((30.8, 22.6), (-14.8, 8.1), (-33.5, 2.1), (-38.3, 0.6), (-30.9, -22.6), (38.3, -0.5))]
    d[NAME] = dict(at=AT, turn=TURN, height='58.0', levels="20", ways=[299634255], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see arcade-tower/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 142, 130])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-36.3, -12.2), (-36.3, -17.4), (36.3, -17.4), (36.3, -12.2)]), ('lawn', 'strip under the trees', {}, [(-36.3, -17.4), (-36.3, -18.6), (36.3, -18.6), (36.3, -17.4)])], [('acacia', x, -18.) for x in (-31., -24.5, -18., -11.5, -5., 5., 11.5, 18., 24.5, 31.)] + [('bush', x, -18.) for x in (-27.7, -14.7, 14.7, 27.7)])
