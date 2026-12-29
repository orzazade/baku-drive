"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-851.57, 823.2, -6.9], 74.41, 'ForeignMinistry'
LINES = [[[-40.0, -35.2], [-23.9, -35.2], [-23.9, 0.5], [-10.3, 0.5], [-10.3, -5.3], [6.3, -5.3], [6.3, 0.5], [23.9, 0.5], [23.9, -35.2], [40.0, -35.2], [40.0, 34.6], [23.9, 34.6], [23.9, 15.0], [12.4, 15.0], [8.8, 26.2], [0.0, 30.0], [-8.8, 26.2], [-12.4, 15.0], [-23.9, 15.0], [-23.9, 34.6], [-40.0, 34.6]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='26', levels='6', ways=[222090633], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see foreign-ministry/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 152, 142]); plot.write(NAME, here, [('plaza', 'pavement before the wings and the fence', pav, [(-43.5, -39.5), (43.5, -39.5), (43.5, -20.), (40., -20.), (40., -35.2), (23.9, -35.2), (-23.9, -35.2), (-40., -35.2), (-40., 34.6), (-43.5, 34.6)]), ('plaza', 'the court', pav, [(-23.9, -35.2), (23.9, -35.2), (23.9, -20.), (24.5, -20.), (24.5, .5), (6.3, .5), (6.3, -7.2), (-10.3, -7.2), (-10.3, .5), (-24.5, .5), (-24.5, -20.), (-23.9, -20.)]), ('lawn', 'lawn left', {}, [(-19.5, -28.), (-9., -28.), (-9., -11.), (-19.5, -11.)]), ('lawn', 'lawn right', {}, [(3., -31.), (19.5, -31.), (19.5, -11.), (3., -11.)])], [('plane', -16.5, -25.), ('pine', -12., -16.), ('pine', -18., -14.), ('plane', 6., -27.), ('pine', 11., -20.), ('plane', 16., -28.), ('pine', 17., -15.), ('pine', 7., -14.), ('plane', -3., -37.8), ('plane', 13., -37.8), ('plane', -20., -37.8), ('pine', 30., -37.6), ('pine', -31., -37.6)])
