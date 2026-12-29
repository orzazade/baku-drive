"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [107.45, 1528.75, 10.1], 252, 'SlavicUniversity'
LINES = [[[-36.5, 0.65], [17.7, 0.65], [17.7, 0], [36.5, 0], [36.5, 43], [14.5, 43], [14.5, 15.4], [-18.4, 15.4], [-18.4, 40.7], [-36.5, 40.7]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='21', levels='5', ways=[222091561], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see slavic-university/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[150, 146, 138]); plot.write(NAME, here, [('plaza', 'forecourt', pav, [(17.8, -2.2), (36.4, -2.2), (36.4, -.4), (17.8, -.4)])], [])
