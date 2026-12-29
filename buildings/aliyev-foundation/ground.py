"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-749.17, -836.35, -20.3], 204.48, 'AliyevFoundation'
LINES = [[[-25.59, -21.45], [14.66, -21.45], [15.72, -8.26], [11.66, -8.33], [13.0, 18.98], [-5.93, 19.85], [-23.53, 20.66]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='33.8', levels='6', ways=[133160748], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see aliyev-foundation/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[150, 142, 128]); plot.write(NAME, here, [('plaza', 'pavement along both fronts', pav, [(-29.4, -25.6), (14.9, -25.6), (14.9, -21.2), (-24.6, -21.2), (-23.3, 20.7), (-27.3, 20.9)])], [])
