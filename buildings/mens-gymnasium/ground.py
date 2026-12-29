"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-136.33, 944.88, -7.9], 341.54, 'MensGymnasium'
LINES = [[[-39.27, -30.2], [39.2, -30.2], [39.2, -13.6], [6.9, -13.6], [6.9, -9.8], [-26.65, -9.8], [-26.65, 21.8], [-13.5, 21.8], [-13.5, 31.0], [-39.27, 31.0]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='26', levels='4', ways=[222091534], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see mens-gymnasium/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 152, 142]); plot.write(NAME, here, [('plaza', 'pavement before the front', pav, [(-42.3, -36.), (39.2, -36.), (39.2, -30.2), (.31, -30.2), (.31, -31.85), (-9.88, -31.85), (-9.88, -32.95), (-19.83, -32.95), (-19.83, -31.85), (-30.02, -31.85), (-30.02, -30.2), (-39.27, -30.2), (-39.27, -12.9), (-39.57, -12.9), (-39.57, -7.2), (-39.27, -7.2), (-39.27, 31.), (-42.3, 31.)])], [])
