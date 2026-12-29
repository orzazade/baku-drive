"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-231.57, 945.71, -6.4], 341.2, 'WorldBusinessCenter'
LINES = [[[-13.98, -13.11], [13.98, -13.11], [13.98, -12.8], [17.89, -12.8], [17.89, 12.8], [13.98, 12.8], [13.98, 13.11], [-0.48, 13.11], [-0.48, 18.0], [-8.48, 18.0], [-8.48, 13.11], [-13.98, 13.11]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='85', levels='20', ways=[383798228], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see world-business-center/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 146, 134]); plot.write(NAME, here, [('plaza', 'pavement along the street', pav, [(13.4, -14.6), (22.6, -14.6), (22.6, 18.), (13.4, 18.)])], [])
