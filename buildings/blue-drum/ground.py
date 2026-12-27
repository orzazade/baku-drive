"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [3116.9, 5183.1, 24.1], 90, 'BlueDrum'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-2.6, -13.2), (0.9, -13.0), (4.4, -11.7), (9.2, -19.7), (15.8, -15.4), (20.3, -9.0), (22.2, -2.3), (21.1, 6.2), (17.0, 13.2), (11.0, 17.9), (4.8, 13.3), (1.9, 14.6), (-2.5, 14.8), (-6.2, 14.1), (-8.0, 19.0), (-14.5, 15.4), (-19.7, 8.5), (-22.1, 0.2), (-20.1, -7.9), (-16.7, -13.8), (-9.9, -19.3), (-6.3, -12.7)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='50.1', levels="16", ways=[306451030], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see blue-drum/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='asphalt', rgb=[84, 84, 86])
plot.write(NAME, here, [('plaza', 'pavement before the annex', pav, [(-16.5, -39.2), (16., -31.4), (16., -27.5), (-16.5, -35.3)]), ('plaza', 'court behind the tower', dict(paving='slab', rgb=[150, 146, 138]), [(-9., 21.), (9., 21.), (9., 28.), (-9., 28.)])], [('cone', 22., -26.), ('cone', 26., -22.), ('cone', 25., -14.), ('cone', 27., -6.)])
