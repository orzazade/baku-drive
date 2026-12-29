"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [221.28, 447.55, -17.0], 156.62, 'YoungSpectators'
LINES = [[[-22.8, -12.78], [-22.0, -15.5], [-18.6, -15.5], [-17.8, -13.5], [-17.76, -18.77], [25.76, -18.77], [25.76, -11.0], [25.35, -11.0], [25.35, 14.6], [-22.8, 14.6]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='27', levels='5', ways=[179120750], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see young-spectators/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[172, 168, 158]); plot.write(NAME, here, [('plaza', 'pavement under the columns and along the front', pav, [(-24.5, -21.6), (28.6, -21.6), (28.6, -11.0), (25.3, -11.0), (25.3, -13.0), (-24.5, -13.0)])], [])
