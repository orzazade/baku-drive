"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [968.5, 1730.0, -8.4], -45.4, 'GreenBazaar'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-70.3, 17.4), (4.0, -55.1), (14.7, -44.2), (62.9, 4.7), (-11.4, 77.2))]
    d[NAME] = dict(at=AT, turn=TURN, height='3.9', levels='2', ways=[384863336], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see green-bazaar/README.md', lines={'0': [line]}, box=[[-38.4, -44.99, -3.4], [49.0, 63.75, 13.95]])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[158, 153, 146])
areas = [('plaza', 'pavement before the front', pav, [(-37., -46.), (47.6, -46.), (47.6, -41.2), (-37., -41.2)]), ('asphalt', 'parking before the front', {}, [(-21., -54.), (48., -54.), (48., -46.), (-21., -46.)]), ('lawn', 'bed at the left corner', {}, [(-36., -53.), (-22.5, -53.), (-22.5, -46.4), (-36., -46.4)]),
         ('plaza', 'pavement on the right', pav, [(47.4, -46.), (51., -46.), (51., 64.), (47.4, 64.)]), ('plaza', 'pavement on the left', pav, [(-39.6, -46.), (-36.8, -46.), (-36.8, 64.), (-39.6, 64.)]), ('asphalt', 'goods yard behind', {}, [(-37., 62.4), (47., 62.4), (47., 66.), (-37., 66.)])]
plot.write(NAME, here, areas, [('plane', -33., -49.5), ('plane', -26.5, -50.), ('bush', -30., -51.)])
