"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [111.5, 538.4, -23.9], 69.7, 'PressHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); turn = lambda L: [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in L]
    wing = [[-22.6, 4.0], [-28.7, 4.5], [-30.0, 28.5], [-15.6, 26.9], [-14.2, 10.7], [-16.8, 8.9], [-17.2, 3.9]]
    d[NAME] = dict(at=AT, turn=TURN, height='18.2', levels='5', ways=[206221698, 206221701], note='No first model: OpenStreetMap outlines in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see press-house/README.md', lines={'0': [turn(((-14.0, 18.3), (-3.1, -11.2), (-17.0, -16.3), (-21.7, -18.2), (-16.4, -32.8), (31.7, -13.4), (26.3, 2.5), (12.6, -4.2), (5.1, 17.0), (2.5, 18.9), (-2.3, 17.5), (-4.1, 22.5))), wing]}, box=[[-29.1, -27.6, -3.5], [25.3, 26.5, 27.5]])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 146, 140]); red = dict(paving='slab', rgb=[150, 74, 56])
areas = [('plaza', 'pavement on 28 May street', pav, [(-32., 25.6), (-32., -15.), (-28.8, -15.), (-28.8, 3.7), (-28.0, 3.7), (-28.0, 25.6)]), ('plaza', 'red paving of the garden', red, [(-28.8, -21.), (9.4, -21.), (9.4, -12.4), (-28.8, -12.4)]), ('lawn', 'lawn with palms', {}, [(-14., -19.6), (5., -19.6), (6.4, -17.6), (5., -15.2), (-14., -15.2), (-16., -17.4)]),
         ('plaza', 'pavement along the right wing', pav, [(-22., -24.), (9.4, -24.), (9.4, -21.), (-22., -21.)]), ('plaza', 'pavement at the end of the right wing', pav, [(9.4, -29.2), (27.4, -29.2), (27.4, -26.6), (9.4, -26.6)]), ('plaza', 'pavement on Bülbül avenue', pav, [(24.3, -26.6), (27.4, -26.6), (27.4, 25.4), (24.3, 25.4)]), ('asphalt', 'yard', {}, [(-14.4, 10.8), (7.0, 10.8), (7.0, 25.3), (-14.4, 25.3)])]
plot.write(NAME, here, areas, [('palm', -10., -17.4), ('palm', -6.5, -16.9), ('palm', -2., -17.6), ('palm', 2.4, -17.2), ('plane', 7.2, -22.6), ('acacia', -30.6, 15.), ('acacia', -30.6, 9.)])
