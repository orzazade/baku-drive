"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1044.8, 2215.9, 44.4], 345.5, 'CityPoint'
LINES = [[[-13.2, -30.5], [13.2, -30.5], [13.2, 32.29], [-13.2, 32.29], [-13.2, 24.7], [-17.0, 22.7], [-17.5, 20.2], [-16.4, 17.5], [-16.4, 9.7], [-13.2, 9.7]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='49', levels='13', ways=[304128484], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see city-point/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[150, 148, 144]); plot.write(NAME, here, [('plaza', 'terrace round the house', pav, [(-19., -37.), (16., -37.), (16., 34.5), (-19., 34.5)])], [])
