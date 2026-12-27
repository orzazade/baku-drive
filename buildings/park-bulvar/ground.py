"""Paving, lawns, roads and trees round the mall for the map: blender -b -P ground.py writes ground.json (ROUND2.md). Axes as in shape.py: x along the house, +y to the avenue, -y to the sea.
Lawns, paths, roads and the row of trees from OpenStreetMap (ODbL), beds and kinds of trees from the photographs of 2010 to 2017. Kerbs, flowers, the low wall, lamps and benches stand in the model (garden.py)."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); top = os.path.dirname(here); sys.path[:0] = [here, os.path.join(top, 'kit')]
import surround
FIRST = json.load(open(os.path.join(top, 'first-outlines.json')))['ParkBulvar']; AT, TURN = FIRST['at'], FIRST['turn']; BOX = (-85.5, -34.9, 81.5, 35.3); GREY = {'paving': 'brick', 'rgb': [150, 153, 152]}          # small grey blocks laid in rows
b = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
PARK = {'under the park trees, 1': b(-58.6, -16.6, -95.4, -75.5), 'under the park trees, 2': b(6.1, 48.6, -94.2, -76.7), 'under the park trees, 3': b(72.9, 115.7, -96.3, -76.4), 'narrow lawn, 1': b(-7.3, -3.2, -94.9, -75.1), 'narrow lawn, 2': b(57.7, 62.5, -94.9, -76.3), 'narrow lawn, 3': b(125., 130.9, -96.6, -77.6),
        'at the promenade, 1': b(-59.8, -17.1, -114.6, -109.2), 'at the promenade, 2': b(6.3, 49., -114.6, -111.), 'at the promenade, 3': b(72., 85.8, -114.6, -111.8), 'at the promenade, 4': b(94.5, 114.6, -114.6, -111.8)}
WEST = {'strip of the western garden, 1': [(-160., -30.), (-107.4, -30.7), (-107.6, -35.8), (-160., -34.6)], 'strip of the western garden, 2': [(-160., -42.), (-96.4, -42.8), (-96., -48.7), (-160., -46.6)], 'strip of the western garden, 3': [(-160., -57.5), (-103.8, -59.5), (-104.7, -69.1), (-160., -66.6)], 'strip of the western garden, 4': [(-160., -77.), (-105.9, -79.4), (-106.2, -93.2), (-126.3, -92.7), (-134.2, -88.2), (-144.7, -85.3), (-160., -84.6)],
        'western garden, slanting': [(-116.7, -23.3), (-157., 14.2), (-160., 14.2), (-160., -21.6)], 'north-western garden, 1': [(-160., 57.), (-86.6, 58.), (-86.3, 46.8), (-160., 45.2)], 'north-western garden, 2': [(-160., 36.5), (-103.7, 36.5), (-103.8, 46.4), (-86.3, 46.8), (-86.2, 25.5), (-160., 24.6)]}


def trees():
    import numpy as np, garden as g
    r = np.random.default_rng(5); T = [('cone', float(x), g.CONES + r.normal(0, .15)) for x in np.arange(-69.5, 116., 5.6)]
    T += [('cone', -90.8, -72.7), ('cone', -81.5, -70.6)]                                                     # the two weeping conifers in the flower beds
    T += [('cypress', -88.6 + 1.0*i, -11.6 + 1.75*i) for i in range(8)]                                       # clipped cypresses at the white corner
    T += [('plane', float(x), -50.2 + r.normal(0, .3)) for x in np.arange(-75., 118., 13.)] + [('plane', float(x), -67.2 + r.normal(0, .3)) for x in (-66., -40., -12., 1., 30., 53., 68., 96.)]
    T += [('bush', *p) for p in ((-81.4, -73.6), (-86.8, -26.), (-84.2, -27.2), (-81., -28.2))]
    for n, q in {**PARK, **WEST}.items():                                                                     # big old trees close together, as in the view from the terrace
        x0, y0 = min(p[0] for p in q), min(p[1] for p in q); x1, y1 = max(p[0] for p in q), max(p[1] for p in q); wide = y1 - y0 > 12; row = [(y0 + y1)/2] if not wide else np.arange(y0 + 4.2, y1 - 2.5, 7.4)
        for j, y in enumerate(row):
            for x in np.arange(x0 + 3. + 3.4*(j % 2), x1 - 2., 8.2 if 'promenade' not in n else 9.):
                p = (float(x + r.normal(0, .7)), float(y + r.normal(0, .35 if not wide else .7))); a = np.array(q); c = np.roll(a, -1, 0); s = (c - a)[:, 0]*(p[1] - a[:, 1]) - (c - a)[:, 1]*(p[0] - a[:, 0])
                if len(set(np.sign(s))) == 1: T.append((str(r.choice(['plane', 'olive', 'tree', 'pine', 'mulberry', 'cone'], p=[.26, .22, .18, .20, .08, .06])), *p))
    for j, y in enumerate((52.4, 57.4, 61.8)):                                                                # dark pines, some planes between them, between car park and avenue
        lo, hi = -51.4 - 2.6*j, 69. + 2.4*j; T += [('plane' if (i + 2*j) % 5 == 4 else 'pine', float(x + r.normal(0, .6)), y + float(r.normal(0, .4))) for i, x in enumerate(np.arange(lo + 2.5*(j % 2), hi, 7.2)) if abs(x + 3.) > 3.]
    T += [(k, float(x), float(y)) for (k, x, y) in [(str(r.choice(['plane', 'pine', 'olive', 'tree'])), x + r.normal(0, 1), y + r.normal(0, 1)) for x in np.arange(108., 140., 8.) for y in np.arange(-21., 34., 9.)]]
    return T


if __name__ == '__main__':
    import garden as g
    lawn = lambda n, q: ('lawn', n, {}, q)
    areas = [('plaza', 'between the mall and the sea', GREY, [(-104., -112.), (150., -114.), (150., -35.), (81.6, -35.), (75.4, -26.), (64., -31.9), (49.4, -30.3), (-70.3, -29.7), (-74.6, -25.), (-104., -24.)]),
             ('plaza', 'court at the western door', GREY, [(-104., -24.), (-74.6, -25.), (-74.7, 1.), (-81.7, 10.3), (-81.8, 36.), (-81.5, 62.), (-88.5, 62.), (-88.5, 25.4), (-92.5, 0.), (-94.8, -20.)]),
             ('plaza', 'along the avenue side of the house', GREY, [(-81.8, 29.9), (76.2, 27.6), (87.4, 37.5), (72., 37.6), (-81.8, 37.6)]),
             ('plaza', 'round the eastern door', GREY, [(81.6, -35.), (150., -35.), (150., 46.2), (99., 46.2), (87.4, 37.5), (76.2, 27.6), (73.6, 9.9), (82., -10.)]),
             ('asphalt', 'car park of the mall', {}, [(-52., 37.6), (72., 37.6), (74., 42.), (69.4, 48.5), (-51.6, 49.4), (-58., 45.)]),
             ('asphalt', 'way in from the avenue', {}, [(-58., 45.), (-51.6, 49.4), (-62., 63.8), (-68., 80.), (-77., 80.), (-69.5, 60.)]), ('asphalt', 'way out to the avenue', {}, [(74., 42.), (80., 50.), (93., 71.), (99., 78.), (92., 80.), (84., 72.), (69.4, 48.5)]),
             lawn('under the pines, between car park and avenue', [(-61.7, 63.6), (-51.6, 49.6), (69.2, 48.7), (78.2, 63.1)]), lawn('strip with the clipped cones', b(-72.4, 150., -45.4, -41.2)), lawn('raised lawn before the house (the model brings it, half a metre up)', b(-66., 58., -38.7, -34.)), lawn('garden, east', b(103.1, 141.7, -26.6, 35.)), lawn('garden, north-east', b(99.7, 141.5, 46.4, 60.))]
    areas += [lawn(f'flower bed {i + 1} (kerb and flowers in the model)', q) for i, q in enumerate(g.FLOWERS + g.BORDER + g.SMALL)] + [lawn(n, q) for n, q in {**PARK, **WEST}.items()]
    surround.write(here, AT, TURN, BOX, areas, trees())
