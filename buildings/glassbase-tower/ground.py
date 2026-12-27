"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [677.6, 1684.9, 21.6], -59.7, 'GlassbaseTower'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in ((-2.3, -26.9), (12.3, -2.0), (18.1, 18.5), (-3.9, 24.1), (-14.9, 26.9), (-18.1, 2.0), (-16.0, -23.9))]
    d[NAME] = dict(at=AT, turn=TURN, height='54.9', levels="17", ways=[384858671], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see glassbase-tower/README.md', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[150, 147, 141])
plot.write(NAME, here, [('plaza', 'pavement of Tabriz street before the house', pav, [(-24.3, -14.6), (5.5, -14.6), (24.5, -9.7), (24.0, -7.6), (4.4, -12.65), (-24.3, -12.65)])], [])
