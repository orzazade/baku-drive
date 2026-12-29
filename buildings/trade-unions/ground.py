"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-500.87, -66.73, -14.8], 161.28, 'TradeUnions'
LINES = [[[-30.38, -15.2], [30.38, -15.2], [30.38, 14.74], [-30.38, 14.42]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='27', levels='6', ways=[133641456], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see trade-unions/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 152, 142]); plot.write(NAME, here, [('plaza', 'pavement along the front and the west side', pav, [(-30.35, -19.2), (34.0, -19.2), (34.0, 14.7), (30.36, 14.7), (30.0, -15.2), (-30.35, -15.2)])], [])
