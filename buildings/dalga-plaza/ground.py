"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-671.67, -1338.81, -23.9], 99.93, 'DalgaPlaza'
LINES = [[[-24.71, -8.34], [-19.33, -8.34], [-19.33, -11.34], [19.33, -11.34], [19.33, -8.34], [24.71, -8.34], [24.71, -2.15], [26.2, -2.15], [26.2, 4.17], [24.71, 4.17], [24.71, 8.24], [-24.71, 8.24], [-24.71, 1.7], [-26.19, 1.7], [-26.19, -2.15], [-24.71, -2.15]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='45', levels='12', ways=[152181029], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see dalga-plaza/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 146, 134]); plot.write(NAME, here, [('plaza', 'pavement before the house', pav, [(-25., -20.), (25., -20.), (25., -8.3), (-25., -8.3)])], [('oleander', -20.0, -17.6), ('cone', -14.3, -17.6), ('oleander', -8.6, -17.6), ('cone', -2.9, -17.6), ('oleander', 2.9, -17.6), ('cone', 8.6, -17.6), ('oleander', 14.3, -17.6), ('cone', 20.0, -17.6)])
