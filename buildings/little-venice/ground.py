"""Paving, lawns, beds and trees round the basin for the map: blender -b -P ground.py writes ground.json (ROUND2.md). Metres of the model (x east, y north). Lawns and paths from OpenStreetMap (ODbL),
trees from the photographs of 2013 to 2020 (README.md). Trees on islands and beds carry "up": they stand on ground the model brings. The basin itself is left out: see "The hole and the water" in the README."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import surround
LAT, LON, TURN = 40.3611261, 49.8357666, 0.
AT = ((LON - surround.onmap.LON)*surround.onmap.EAST, (LAT - surround.onmap.LAT)*surround.onmap.NORTH)
BOX = (-42.3, -86.6, 42.2, 86.3)
# the outer edge of the kerb, against the clock (README.md)
EDGE = [(-32.5, -79.2), (16.7, -86.6), (42.2, 82.7), (12.6, 86.3), (10., 85.), (7.8, 81.9), (6.5, 80.3), (-10.6, 80.1), (-34.1, 49.8), (-42.3, 39.2), (-28., 29.1), (-26.9, 31.3), (-26.8, 34.9), (-15.5, 33.2)]
LAWNS = {'strip with willows at the kerb, 1': [(28., -60.9), (23.9, -86.7), (30., -87.6), (34., -61.8)], 'strip with willows at the kerb, 2': [(33., -28.2), (29., -54.), (35., -54.9), (39., -29.1)], 'strip with willows at the kerb, 3': [(40.7, 20.1), (34.1, -21.6), (40.2, -22.5), (46.8, 19.2)],
         'strip with willows at the kerb, 4': [(46.1, 53.4), (42.1, 27.6), (48.1, 26.6), (52.1, 52.5)], 'strip with willows at the kerb, 5': [(48.7, 76.9), (46.2, 60.7), (52.2, 59.7), (54.8, 75.9)],
         'park lawn, east': [(51.1, -2.3), (38.9, -90.3), (61.3, -93.9), (69.6, -4.1)], 'park lawn, north-east': [(64.3, 67.), (54.1, 6.7), (69.6, 5.1), (74.9, 65.6)], 'park lawn, north': [(36.7, 124.1), (33., 97.1), (11.7, 98.1), (-3.2, 107.6), (10.6, 128.8)],
         'park lawn, behind the round bed': [(46.6, 122.2), (42.5, 95.9), (50.6, 98.2), (58.4, 97.3), (61.7, 120.)], 'round flower bed': [(51.1, 90.3), (49., 88.3), (48.8, 85.4), (50.8, 83.2), (53.7, 83.1), (55.9, 85.), (56., 88.), (54.1, 90.1)],
         'park lawn, south': [(7.4, -94.7), (1.7, -130.7), (25.3, -134.4), (27.8, -119.3), (47., -122.5), (53.7, -101.7)], 'park lawn, south-west': [(-38.7, -115.6), (-34.3, -89.2), (0., -94.4), (-4.5, -121.2)],
         'bank of the western canal': [(-33.1, -78.7), (-16.2, 32.8), (-27.3, 34.), (-27.3, 31.3), (-28.2, 28.7), (-41.7, 38.6), (-47.4, 43.), (-51.6, 39.6), (-40., 26.), (-48.8, -23.7), (-52.7, -44.7), (-56., -75.4)], 'bank in the north-west': [(-10.6, 80.3), (-15.2, 83.2), (-38.7, 53.6), (-34.3, 50.3)]}


def trees():
    """(kind, x, y, up) of all that grows. up: 12 cm on the beds, 6 on the two lawns, 0 on the terraces."""
    bed, lawn = .12, .06; T = []; add = lambda kind, spots, *up: T.extend((kind, x, y, *up) for x, y in spots)
    add('tree', [(9., -70.), (11., -64.), (13., -45.), (14., -41.), (17., -28.), (18., -24.), (15., -23.), (11.2, -49.5), (15.4, -34.6), (16., -13.), (18., -11.), (20., -8.)], bed)          # white-barked poplars
    add('olive', [(18., -6.4), (19., 5.), (22., 10.), (21.2, 14.6), (17.6, -13.8), (26.4, 57.4), (29.8, 65.)], bed); add('oleander', [(24., 34.), (26.4, 31.6), (22.6, 36.2), (19.6, 8.), (25.6, 53.), (28.4, 61.6), (10., -67.), (12.6, -61.4)], bed)
    add('pine', [(-21., -69.4), (-12.4, -61.8), (-5., -66.), (-17., -52.6), (-1.6, -58.4), (-9., -71.)], lawn); add('olive', [(-15., -70.6), (-20., -60.), (-8.4, -54.6), (-16.4, -64.), (-12.6, -56.6), (-7.6, -61.), (-19.6, -55.4), (-3.4, -71.6)], lawn)
    add('tree', [(-16., 54.), (-15.4, 61.)], lawn); add('olive', [(-20.8, 49.4), (-20., 44.)], lawn)
    add('tree', [(-12., -12.), (6.6, -13.6), (6., 28.)], 0.); add('olive', [(6.2, 5.6), (9.6, 16.8), (11.4, 24.6)], 0.)          # in square holes of the terraces
    line = lambda a, b, step, kinds, off=0.: [(kinds[i % len(kinds)], a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t) for n in [max(1, round(((a[0] - b[0])**2 + (a[1] - b[1])**2)**.5/step))] for i in range(n + 1) for t in [(i + off*(i % 2))/n]]
    for q in ('1', '2', '3', '4', '5'):                      # willows, now and then an olive, on the strips along the kerb
        a, b, *_ = LAWNS['strip with willows at the kerb, ' + q]; b, a = sorted((a, b), key=lambda p: p[1]); T += [t for t in line((b[0] + 2.4, b[1] + 1.6), (a[0] + 2.4, a[1] - 1.6), 6.2, ('tree', 'tree', 'olive'))]
    T += line((44., -86.), (54.5, -8.), 11., ('olive', 'pine', 'tree')) + line((54., -84.), (64., -10.), 12.5, ('tree', 'olive', 'cone', 'pine')) + line((58.6, 12.), (67.6, 62.), 10., ('pine', 'tree', 'olive')) + line((66., 14.), (72., 58.), 13., ('olive', 'cone'))
    T += line((14., 103.), (34., 101.), 7., ('tree', 'olive', 'pine')) + line((8., 114.), (34., 111.), 8.5, ('pine', 'olive')) + line((46., 102.), (57., 116.), 7., ('tree', 'pine')) + [('oleander', 52.6, 86.7), ('bush', 50.6, 85.), ('bush', 54.4, 85.2), ('bush', 50.8, 88.5), ('bush', 54., 88.4)]
    T += line((-41., -74.), (-28.5, 22.), 9., ('pine', 'olive', 'pine')) + line((-49., -66.), (-41., -10.), 11., ('olive', 'pine')) + line((-35., 56.), (-14.6, 81.), 6.5, ('tree', 'pine', 'olive')) + line((-43.5, 34.), (-50., 38.6), 5., ('olive',))
    T += line((-34., -94.), (-6., -98.4), 8., ('olive', 'pine')) + line((12., -99.6), (48., -105.), 8.5, ('pine', 'olive', 'tree')) + line((-32., -106.), (44., -114.), 12., ('pine', 'pine', 'tree'))
    return T


if __name__ == '__main__':
    GREY, PALE = {'paving': 'slab', 'rgb': [150, 146, 140]}, {'paving': 'slab', 'rgb': [168, 160, 152]}          # grey stone slabs, 1.2 x .8 m; south of the basin a little lighter
    E = EDGE
    areas = [('plaza', 'path along the eastern kerb', GREY, [E[1], (30.2, -90.), (38.4, -92.), (54., 2.), (66., 72.), (66., 80.), (57., 95.), (43., 94.6), E[2]]),
             ('plaza', 'tarred court north of the basin', {'paving': 'tar', 'rgb': [112, 104, 98]}, [E[2], (43., 94.6), (44., 97.4), (32., 96.5), (10., 97.), (-6., 104.), (-14., 101.), (-15., 84.), E[7], E[6], E[5], E[4], E[3]]),
             ('plaza', 'path south of the basin', PALE, [(-56., -76.), E[0], E[1], (38.4, -92.), (38.8, -100.2), (0., -94.), (-56., -85.6)])]
    areas += [('lawn', n, {}, q) for n, q in LAWNS.items()]
    surround.write(here, AT, TURN, BOX, areas, trees())
