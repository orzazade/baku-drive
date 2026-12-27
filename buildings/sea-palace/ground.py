"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-133.4, -3059.3, -11.8], -20.4, 'SeaPalace'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((0.5, 32.2), (-20.8, 24.2), (-6.6, -13.8), (-30.9, -22.9), (-24.1, -40.9), (45.0, -15.2), (37.8, 4.0), (14.3, -4.8)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='37.2', levels="6", ways=[370816533], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see sea-palace/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[158, 154, 146])
plot.write(NAME, here, [('plaza', 'court between the garden wall and the palace', pav, [(-36.5, -37.9), (38., -37.9), (38., -30.2), (-36.5, -30.2)]), ('plaza', 'pavement before the garden wall', pav, [(-38.6, -42.), (38.8, -42.), (38.8, -38.8), (-38.6, -38.8)])], [('cone', float(x), -40.4) for x in (-34, -26, -18, -10, 10, 18, 26, 34)])
