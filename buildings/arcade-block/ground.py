"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [343.6, 1834.0, 25.6], 342.5, 'ArcadeBlock'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-18.1, 8.3), (-10.0, -17.1), (18.2, -8.2), (10.1, 17.2)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='54.8', levels="18", ways=[384855590], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see arcade-block/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='asphalt', rgb=[92, 92, 92])
plot.write(NAME, here, [('plaza', 'pavement before the terrace', pav, [(-20., -16.9), (15.5, -16.9), (15.5, -16.3), (-16.3, -16.3), (-16.3, -10.), (-20., -10.)])], [])
