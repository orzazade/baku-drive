"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-2528.1, -23.3, 92.1], 263.3, 'ArchitectureUniversity'
LINES = [[[-53, -2.73], [65, -2.73], [65, 18.5], [32.75, 18.5], [32.75, 28.35], [20.25, 28.35], [20.25, 18.5], [-23.35, 18.5], [-23.35, 22.05], [-35.55, 22.05], [-35.55, 18.5], [-53, 18.5]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='58', levels='14', ways=[371620312], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see architecture-university/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[150, 148, 144]); plot.write(NAME, here, [('plaza', 'pavement along the garden side', pav, [(-54., -8.5), (72., -8.5), (72., -2.), (-54., -2.)])], [])
