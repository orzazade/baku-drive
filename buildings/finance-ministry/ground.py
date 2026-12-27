"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-558.4, 1932.8, 25.5], -106.1, 'FinanceMinistry'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-16.5, 17.7), (-11.9, 1.6), (-32.7, -4.3), (-26.5, -25.8), (-4.0, -19.3), (-0.4, -31.8), (64.5, -13.2), (47.1, 47.1), (-19.5, 28.0))]
    d[NAME] = dict(at=AT, turn=TURN, height='23.5', levels='5', ways=[5686332], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see finance-ministry/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[176, 172, 164])
areas = [('plaza', 'pavement before the front', pav, [(-31., -65.6), (32.7, -65.6), (32.7, -58.1), (-31., -58.1)]), ('lawn', 'strip with trees at the street, left', {}, [(-31., -68.4), (-9., -68.4), (-9., -65.6), (-31., -65.6)]), ('lawn', 'strip with trees at the street, right', {}, [(11., -68.4), (32.7, -68.4), (32.7, -65.6), (11., -65.6)]), ('plaza', 'way to the stairs', pav, [(-9., -68.4), (11., -68.4), (11., -65.6), (-9., -65.6)])]
plot.write(NAME, here, areas, [('cone', x, -60.4) for x in (-28.6, -25.2, -21.8, -18.4, -15., 16.8, 20.2, 23.6, 27.)] + [('plane', x, -67.) for x in (-28., -21., -14., 16., 23., 30.)])
