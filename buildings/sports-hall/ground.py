"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-635.4, -1256.2, -23.9], 99.5, 'SportsHall'
LINES = [[[-44.86, -26.23], [44.84, -26.23], [44.84, 27.0], [45.4, 27.0], [45.4, 36.2], [36.2, 36.2], [36.2, 31.8], [30.6, 31.8], [30.6, 26.23], [-44.86, 26.23]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='19', levels='5', ways=[118055768], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see sports-hall/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[150, 144, 134]); plot.write(NAME, here, [('plaza', 'pavement along the avenue', pav, [(-46., -35.5), (47., -35.5), (47., -28.6), (-46., -28.6)])], [])
