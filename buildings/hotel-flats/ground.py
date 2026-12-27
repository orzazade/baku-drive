"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [429.3, 1819.2, 32.7], -107.5, 'HotelFlats'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((21.0, 17.2), (-27.2, 2.1), (-21.1, -17.2), (27.1, -2.0))]
    d[NAME] = dict(at=AT, turn=TURN, height='52.3', levels="16", ways=[135542559], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see hotel-flats/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[120, 116, 108])
plot.write(NAME, here, [('plaza', 'pavement before the shops', pav, [(-10.4, -25.2), (-10.4, -30.2), (10.1, -30.2), (10.1, -25.2)]), ('lawn', 'bed of earth behind the low wall', {}, [(.2, -29.3), (.2, -31.6), (10.1, -31.6), (10.1, -29.3)])], [('bush', 1.6, -30.5), ('oleander', 3.4, -30.4), ('palm', 5.4, -30.5), ('bush', 7.2, -30.4), ('oleander', 9.0, -30.5)])
