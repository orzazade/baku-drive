"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [551.85, 165.4, -20.9], 336.4, 'RadissonBaku'
LINES = [[[-34, 0], [33.9, 0], [33.9, 0.6], [50, 0.6], [50, 3.4], [54.7, 3.4], [54.7, 12.7], [64.9, 12.7], [64.9, 22.8], [38.5, 22.8], [38.5, 16.8], [33.9, 16.8], [33.9, 18.3], [-9, 18.3], [-9, 35.6], [-34, 35.6]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='36.5', levels='9', ways=[152192676, 715443020, 1414182639, 1414182643], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see radisson-baku/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[140, 138, 134]); plot.write(NAME, here, [('plaza', 'under the canopy', pav, [(37.8, -3.4), (49.4, -3.4), (49.4, -1.95), (44.5, -1.95), (44.5, -.55), (37.8, -.55)]), ('plaza', 'under the entrance roof', pav, [(-28.9, -2.6), (-17.1, -2.6), (-17.1, -.1), (-28.9, -.1)])], [])
