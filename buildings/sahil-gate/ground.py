"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [182.60, 195.59, -17.5], -113.293, 'SahilHouse'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    old = open(f).read(); d = json.loads(old); line = [[-19.6, 0.], [37.7, 0.], [41.5, 4.45], [41.5, 47.4], [25.6, 47.4], [25.6, 14.8], [-19.6, 14.8]]
    d[NAME] = dict(at=AT, turn=TURN, height='47.4', levels='12', ways=[3793136], note='No first model. The outline is only a PART of relation 3793136 of OpenStreetMap, in metres of the model (x along the avenue to the north, y to the back): the older houses west of y = 47.4 in the same outline stay, see sahil-gate/README.md. The height in `at` is estimated from the land', lines={'0': [line]}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
pav = dict(paving='slab', rgb=[126, 120, 110])
plot.write(NAME, here, [('plaza', 'pavement before the shops and both gates', pav, [(-19.6, 0.), (-19.6, -4.6), (39.7, -4.6), (45.9, 2.7), (45.9, 47.4), (41.5, 47.4), (41.5, 4.45), (37.7, 0.)])], [])
