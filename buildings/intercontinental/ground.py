"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [258.7, 151.8, -17.9], 334.4, 'InterContinental'
LINES = [[[-27.6, 0], [27.6, 0], [27.6, 32.4], [-7.87, 32.4], [-7.87, 35.0], [-27.6, 35.0]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='39', levels='9', ways=[469204315], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see intercontinental/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[156, 150, 140]); plot.write(NAME, here, [('plaza', 'forecourt', pav, [(-7.9, -.2), (7.9, -.2), (7.9, 4.), (-7.9, 4.)])], [])
