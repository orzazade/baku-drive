"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-647.91, 753.54, -7.9], 340.16, 'Courtyard'
LINES = [[[-82.9, -22.5], [83.4, -22.5], [81.4, 29.02], [61.45, 29.02], [61.45, -0.8], [-80.9, -0.8]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='71', levels='8', ways=[383798214], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see courtyard/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 152, 142]); plot.write(NAME, here, [('plaza', 'pavement before the front', pav, [(-86., -31.), (87., -31.), (87., 29.), (81.4, 29.), (81.4, -3.6), (83.4, -3.6), (83.4, -22.5), (65.97, -22.5), (65.97, -20.5), (24.6, -20.5), (24.6, -25.5), (-17.9, -25.5), (-17.9, -20.5), (-65.47, -20.5), (-65.47, -22.5), (-82.9, -22.5), (-82.9, -.8), (-86., -.8)])], [])
