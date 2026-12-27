"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [2531.0, 2061.0, -12.5], 178.64, 'WhiteTowers'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); c, s = cos(radians(TURN)), sin(radians(TURN)); lines = [[[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in q] for q in (((-42.4, 22.4), (-41.5, -14.4), (-16.9, -13.8), (-17.4, 3.7), (16.6, 4.5), (17.0, -14.0), (42.8, -13.4), (41.8, 24.5)),)]
    d[NAME] = dict(at=AT, turn=TURN, height='50.4', levels="16", ways=[299020456], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see white-towers/README.md', lines={'0': lines}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
import plot
pav = dict(paving='slab', rgb=[150, 147, 140])
plot.write(NAME, here, [('plaza', 'pavement before the towers', pav, [(-42., -28.8), (17., -28.8), (42., -27.5), (42., -22.2), (-42., -22.2)])], [])
