"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [104.63, 40.36, -17.0], 71.05, 'MaritimeAcademy'
LINES = [[[-17.04, -25.79], [20.16, -25.79], [17.94, 25.79], [-20.16, 22.5]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='22', levels='4', ways=[152192175], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see maritime-academy/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 152, 142]); plot.write(NAME, here, [('plaza', 'pavement along both streets', pav, [(-20.2, -30.0), (20.3, -30.0), (20.2, -25.8), (-17.0, -25.8), (-20.2, 22.5), (-23.4, 22.4)])], [])
