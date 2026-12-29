"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-1176.03, -743.15, 23.0], 70.34, 'CabinetMinisters'
LINES = [[[-122.64, 57.24], [-48.35, 3.61], [-43.06, 1.19], [-37.86, 0.29], [-31.7, 0.0], [50.92, 0.0], [50.5, 19.05], [32.46, 18.49], [32.89, 14.94], [-32.94, 16.16], [-37.37, 17.11], [-40.25, 18.56], [-45.74, 22.22], [-113.33, 69.63]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='20', levels='6', ways=[152317190], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see cabinet-of-ministers/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[150, 142, 128]); plot.write(NAME, here, [('plaza', 'pavement along the front', pav, [(-125.6, 53.1), (-50.4, -1.2), (-44.4, -3.9), (-38.4, -4.9), (-31.7, -5.2), (51., -5.2), (51., .1), (-31.7, .1), (-37.8, .4), (-43., 1.3), (-48.3, 3.7), (-122.6, 57.4)])], [])
