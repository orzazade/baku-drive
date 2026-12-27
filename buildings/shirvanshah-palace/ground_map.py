"""Writes ground.json: what lies flat and what grows round the palace, for the map (ROUND2.md). Here in metres of the model, x east, y north.
python3 ground_map.py          The outlines follow OpenStreetMap (ODbL), the trees the photographs. Trees inside the walls stand on the courts of the model: `up` is how high, over its zero."""
import json, os
from math import cos, radians
LAT, LON = 40.366206, 49.833208          # zero of the model on OpenStreetMap
def place(x, y): return [round(LAT + y/111132, 7), round(LON + x/(111320*cos(radians(LAT))), 7)]
AREAS = [
    ('plaza', 'lane along the terrace wall', 'setts', (124, 118, 109), [(-18.4, 40.5), (-7., 40.5), (-7., 13.9), (-10., 13.4), (-43.2, 8.), (-50., 9.8), (-49., 16.), (-35.7, 12.4), (-18.6, 15.3)]),
    ('plaza', 'lane in the north', 'setts', (124, 118, 109), [(-7., 39.3), (18.1, 39.2), (36.4, 16.4), (55., -9.2), (61., -5.5), (41., 21.), (24., 43.), (20., 46.), (-7., 46.)]),
    ('plaza', 'lane before the gate of Murad', 'setts', (128, 121, 110), [(55., -9.2), (54.6, -17.5), (54.3, -28.4), (62.5, -28.4), (63.5, -4.), (61., -5.5)]),
    ('plaza', 'lane in the south', 'slab', (150, 141, 126), [(54.1, -28.6), (31.6, -40.8), (8.4, -45.2), (5.5, -52.), (24., -55.), (56., -51.), (62.5, -28.4)]),
    ('plaza', 'lane west of the baths', 'slab', (150, 141, 126), [(-53.5, -24.4), (-58.8, -17.2), (-65.4, 7.2), (-71., 6.), (-64., -20.), (-57., -28.)]),
    ('lawn', 'garden across the lane', None, None, [(-34.6, 30.3), (-35.7, 12.6), (-18.8, 15.5), (-18.4, 32.)]),
    ('lawn', 'garden, north part', None, None, [(-32.1, 38.2), (-34.2, 32.), (-18.6, 33.5), (-20.5, 42.5), (-28.7, 39.4)])]
TREES = {'palm': [(-22.5, 19.5), (-27., 24.), (-32., 18.), (-23., 28.5), (-31., 27.), (47.5, -7.5, -1.5)], 'bush': [(-20.5, 17.5), (-25., 17.), (-29.5, 15.8), (-20.3, 24.5), (-28., 29.), (-33.5, 23.), (46., -10., -1.5), (50.5, -14.6, -1.5), (15.8, -26.5, -2.4)],
         'cypress': [(-19.2, -5.2, -7.), (-17.8, -3.6, -7.)], 'mulberry': [(-10.6, 1.5, -5.8), (-10.8, 6., -5.4), (-11., 10.5, -5.1), (20.5, -26.5, -2.4)], 'plane': [(8.6, -36., -2.4), (-24.5, 36.), (-30.5, 35.), (-62., -24.), (-68., -8.)], 'oleander': [(48., -14.8, -1.5), (45.5, -14.6, -1.5), (52.3, -12., -1.5)], 'pine': [(-21., 39.), (60., -33.)]}
if __name__ == '__main__':
    d = dict(areas=[dict(kind=k, name=n, **(dict(paving=p, rgb=list(c)) if p else {}), outline=[place(*q) for q in o]) for k, n, p, c, o in AREAS], trees=[dict(kind=k, lat=place(*q[:2])[0], lon=place(*q[:2])[1], **(dict(up=q[2]) if len(q) > 2 else {})) for k, l in TREES.items() for q in l])
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ground.json'), 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n'); print(len(d['areas']), 'areas', len(d['trees']), 'trees')
