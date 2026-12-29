"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-174.19, 590.55, -8.9], 343.22, 'Sapphire'
LINES = [[[-35.92, -14.15], [36.37, -13.29], [36.32, 8.66], [-36.37, 8.61]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='51', levels='16', ways=[178623077], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see sapphire/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 152, 142]); plot.write(NAME, here, [('plaza', 'pavement on the south side and before the front', pav, [(-35.9, -17.6), (40.0, -17.0), (40.0, 8.66), (36.32, 8.66), (36.37, -13.29), (-35.92, -14.15)])], [])
