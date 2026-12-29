"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [2462.0, 1442.2, -26.9], 350, 'DemirchiTower'
LINES = [[[-21.3, 0], [21.3, 0], [21.3, 28.5], [12, 28.5], [12, 33.8], [6.75, 33.8], [6.75, 38.1], [-11.2, 38.1], [-11.2, 28.5], [-21.3, 28.5]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='108', levels='25', ways=[389885584], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see demirchi-tower/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[156, 154, 150]); plot.write(NAME, here, [('plaza', 'forecourt', pav, [(-21., -10.2), (21., -10.2), (21., 2.7), (-21., 2.7)])], [])
