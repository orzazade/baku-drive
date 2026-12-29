"""Writes ground.json; with `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [-988.36, 916.86, -6.9], 0, 'NizamiMall'
LINES = [[[10.5, -55.4], [36.22, -48.6], [40.21, -48.13], [41.94, -46.22], [41.4, -42.87], [40.28, -40.65], [26.1, 15.9], [3.73, 40.03], [3.33, 41.31], [0.64, 45.49], [-2.74, 49.16], [-6.52, 52.43], [-10.68, 55.17], [-15.46, 56.56], [-20.44, 56.59], [-25.37, 55.84], [-30.09, 54.2], [-34.39, 51.69], [-37.98, 48.23], [-40.44, 43.9], [-42.36, 39.29], [-42.5, 16.9], [-22.5, 16.2], [-21.9, 29.3], [-12.4, 31.6], [9.3, 7.2], [17.5, -24.6], [9.8, -26.7], [11.3, -33.2], [5.1, -35.0]]]


def entry():
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old)
    d[NAME] = dict(at=AT, turn=TURN, height='76', levels='18', ways=[383798607], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see nizami-mall/README.md', lines={'0': LINES}, box=json.load(open(os.path.join(here, 'lines.json')))['box'])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')


if __name__ == '__main__':
    if 'list' in sys.argv: entry()
    import plot
    pav = dict(paving='slab', rgb=[158, 152, 142]); plot.write(NAME, here, [('plaza', 'pavement along the shops', pav, [(52.7, -44.8), (38.9, 9.9), (34.5, 19.6), (9.5, 45.5), (7.2, 50.1), (3.3, 54.4), (-0.9, 58.2), (-6.0, 61.7), (-13.0, 64.3), (-19.7, 64.7), (-25.7, 64.0), (-31.7, 62.2), (-37.5, 59.3), (-42.7, 55.0), (-46.8, 49.1), (-49.1, 44.1), (-43.3, 41.7), (-41.3, 46.3), (-38.2, 50.7), (-34.1, 54.1), (-29.5, 56.4), (-24.5, 57.9), (-19.4, 58.5), (-14.1, 58.2), (-9.0, 56.3), (-4.8, 53.4), (-1.0, 50.0), (2.4, 46.2), (5.3, 41.6), (28.2, 16.5), (30.5, 8.3), (33.8, 9.1), (41.0, -19.5), (47.6, -46.1)])], [('plane', 50.6, -44.9), ('plane', 48.9, -38.1), ('plane', 47.1, -30.8), ('plane', 25.7, 25.1), ('plane', 11.4, 39.8), ('plane', 7.7, 43.8), ('plane', 4.0, 47.9), ('plane', 0.2, 51.9)])
