"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-248.95, 867.75, -8.9], 341.0, 'WinterParkHouse'
LINES = [[[-59.29, 0.0], [-29.64, 0.0], [-29.64, -0.6], [8.56, -0.6], [8.56, 0.0], [38.21, 0.0], [38.21, 17.0], [42.26, 17.0], [42.26, 4.71], [46.16, 4.71], [46.16, 2.91], [54.96, 2.91], [54.96, 4.71], [58.86, 4.71], [58.86, 36.61], [42.26, 36.61], [42.26, 17.4], [38.21, 17.4], [38.21, 19.42], [-59.29, 19.42]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='61', levels='11', ways=[383798239], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see winter-park-house/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 146, 134]); plot.write(NAME, here, [('plaza', 'pavement before the house', pav, [(-59.3, -4.5), (59.2, -4.5), (59.2, 4.6), (38.3, 4.6), (38.3, -.6), (-59.3, -.6)])], [])
