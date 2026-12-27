"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [4804.8, 4625.5, 14.3], 142.7, 'SailHospital'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((8.9, 55.2), (-28.1, 27.0), (-30.6, 21.8), (-31.0, 15.9), (-29.0, 10.0), (-24.6, 3.0), (54.4, -100.0), (69.7, -89.1), (-10.3, 16.3), (20.4, 39.6)), ((1.7, 65.0), (8.9, 55.2), (20.4, 39.6), (56.1, -8.7), (69.9, 1.4), (19.1, 70.1), (15.5, 75.1)), ((69.9, 1.4), (56.1, -8.7), (28.4, -29.0), (40.1, -44.8), (96.5, -3.4), (34.0, 81.0), (19.1, 70.1)))]
    d[NAME] = dict(at=AT, turn=TURN, height='70.0', levels="16", ways=[1063021330,1063021331,1063021332], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see sail-hospital/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[160, 154, 142])
plot.write(NAME, here, [('plaza', 'forecourt of the hospital', pav, [(-42., -64.), (16., -64.), (24., -44.), (24., -34.), (14., -26.), (-1., -34.), (-42., -35.)]), ('plaza', 'yard behind the stone wall', pav, [(-90., -60.4), (-43., -60.4), (-43., -50.), (-58., -50.), (-58., -43.), (-76., -43.), (-90., -50.)])], [('pine', float(x), -64.5) for x in (-88, -81, -72, -66, -57, -50)] + [('cone', -46., -65.), ('cone', -36., -63.), ('cone', -31., -63.)])
