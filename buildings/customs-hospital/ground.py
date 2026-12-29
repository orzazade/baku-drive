"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-2028.0, 917.2, 79.1], 84.9, 'CustomsHospital'
LINES = [[[-19.6, 0], [-12.1, 0], [-12.1, -4.68], [-9.23, -4.0], [-6.35, -3.49], [-3.48, -3.15], [-0.6, -2.97], [2.27, -2.97], [5.15, -3.13], [8.02, -3.47], [10.9, -3.97], [10.9, 1], [20.3, 0.7], [20.3, 32], [7.7, 32], [7.7, 35.2], [5.2, 35.2], [5.2, 37], [-3.3, 37], [-3.3, 35.2], [-6.0, 35.2], [-6.0, 32], [-19.6, 32]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='39', levels='9', ways=[219973450], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see customs-hospital/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[150, 146, 140]); plot.write(NAME, here, [('plaza', 'forecourt', pav, [(-20., -13.), (21., -13.), (21., .2), (-20., .2)])], [])
