"""What lies and grows round the terrace: writes ground.json and places.json beside this file.    python3 highland-park/ground.py
Outlines and roads from OpenStreetMap (ODbL), kinds of plants from the photographs in SOURCES.md. Metres of the model turned into degrees by shape.deg."""
import json, os, random
from math import hypot
import shape as H
HERE = os.path.dirname(os.path.abspath(__file__)); R = random.Random(7); L = H.local; areas, trees = [], []
ROADS = [[L(*q) for q in w] for w in ([(-1027, -1552), (-1026, -1549), (-1028, -1546), (-1035, -1541), (-1038, -1537), (-1044, -1527), (-1065, -1494), (-1067, -1492), (-1089, -1448), (-1092, -1438), (-1096, -1420), (-1098, -1393), (-1098, -1382), (-1097, -1358), (-1092, -1278)],
         [(-1072, -1448), (-1057, -1471), (-1053, -1480), (-1053, -1485), (-1056, -1489), (-1065, -1494)], [(-1026, -1549), (-1024, -1545), (-1022, -1540), (-1018, -1531), (-1018, -1516), (-1023, -1493)], [(-992, -1503), (-989, -1501), (-989, -1495), (-992, -1484), (-1006, -1433), (-1004, -1423), (-1026, -1352), (-1031, -1346), (-1038, -1343), (-1061, -1333)],
         [(-1038, -1567), (-1064, -1557), (-1073, -1553), (-1083, -1547), (-1090, -1540), (-1194, -1417)], [(-1102, -1554), (-1101, -1555), (-1084, -1565), (-1070, -1568), (-1038, -1567), (-1026, -1549)], [(-1071, -1396), (-1084, -1402), (-1108, -1402)])]
WIDTH = [4.6, 3.6, 3.4, 2.6, 3.2, 3.2, 3.]


def far(p, a, b):
    d = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0])*d[0] + (p[1] - a[1])*d[1])/((d[0]**2 + d[1]**2) or 1))); return hypot(p[0] - a[0] - t*d[0], p[1] - a[1] - t*d[1])
def inside(p, O): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0])*(p[1] - a[1])/(b[1] - a[1]) + a[0] for a, b in zip(O, O[1:] + O[:1])) % 2 == 1
def area(kind, name, O, **k): areas.append(dict(kind=kind, name=name, **k, outline=[H.deg(*q) for q in O]))
def tree(kind, x, y, up=None): la, lo = H.deg(x, y); trees.append(dict(kind=kind, lat=la, lon=lo, **({} if up is None else {'up': round(up, 2)})))
import terrace_lines as T
BUILT = [H.TERRACE, T.PATH_W, T.PATH_E, T.CAFE, [(-14.9, -51.4), (14.9, -51.4), (14.9, 1), (-14.9, 1)], [(-4.9, -109), (4.9, -109), (4.9, -50), (-4.9, -50)], [(10, 0), (22, 0), (22, 28), (10, 28)]]


def wood(O, kinds, n, gap):
    """n plants inside an outline, clear of roads, walls and each other."""
    xs, ys = [q[0] for q in O], [q[1] for q in O]; got = []
    for _ in range(4000):
        if len(got) == n: break
        p = R.uniform(min(xs), max(xs)), R.uniform(min(ys), max(ys))
        if not inside(p, O) or any(hypot(p[0] - q[0], p[1] - q[1]) < gap for q in got) or any(far(p, a, b) < w for r, w in zip(ROADS, WIDTH) for a, b in zip(r, r[1:])): continue
        if any(inside(p, B) or min(far(p, a, b) for a, b in zip(B, B[1:] + B[:1])) < 2. for B in BUILT): continue
        got.append(p); tree(R.choice(kinds), *p)


STONE = [214, 205, 190]
if __name__ == '__main__':
    area('plaza', 'walk from the road to the terrace', [(-1.2, 113.), (10.6, 113.), (10.6, 119.), (5.2, 121.)] + [L(-1017., -1493.), L(-1014.8, -1516.), L(-1014.8, -1532.), L(-1023.6, -1550.), L(-1027.6, -1547.5), L(-1019.8, -1530.), L(-1019.8, -1516.)], paving='slab', rgb=STONE)
    area('plaza', 'court at the foot of the curved stairs', [(27.9, 1.), (30.5, 2.), (31.5, 13.), (30.5, 25.), (27.9, 26.)], paving='slab', rgb=STONE)
    area('plaza', 'walk to the court of the waterfall', [(31., 12.), L(-1084., -1404.5), L(-1104., -1404.5), L(-1104., -1399.5), L(-1084., -1399.5), (31., 16.5)], paving='slab', rgb=STONE)
    area('plaza', 'foot of the big stairs', [(-6., -108.), (6., -108.), (6., -113.), (-6., -113.)], paving='slab', rgb=STONE)
    area('lawn', 'between the white terrace, the cafe and the court', [(11.2, 28.2), (30.4, 26.4), (40., 24.), (40., 62.), (33., 64.4), (11.2, 64.8)])
    area('lawn', 'west of the big stairs', [(15., -19.), (14.2, -9.), (17.4, -2.8), (28.4, .8), (31., 1.8), (33., -8.), (30., -52.), (15., -52.)])
    area('lawn', 'east of the big stairs', [(-15., -19.), (-14.2, -9.), (-19.4, -2.), (-20., 2.4), (-23.6, 1.6), (-31.6, 11.3), (-33., -4.), (-30., -52.), (-15., -52.)])
    area('lawn', 'under the east wall', [(-31.6, 11.6), (-22.7, 21.4), (-23.3, 31.2), (-22.2, 43.), (-17., 47.9), (-17.1, 66.4), (-18., 110.2), (-24., 110.), (-24., 66.), (-29., 48.), (-34., 30.), (-36., 12.)])
    O = [L(*q) for q in ((-1033., -1559.), (-1064., -1552.5), (-1080., -1545.), (-1090., -1534.), (-1097., -1500.), (-1072., -1494.), (-1049., -1527.), (-1042., -1539.), (-1031., -1548.))]; area('lawn', 'between the road and the walks, south of the terrace', O)
    # planted, seen in photographs: hedges in the strips beside the stairs (their earth is at these heights)
    for s in (-1, 1):
        for y1, y0, z in ((-.9, -6.4, -4.6), (-7.6, -12.4, -5.2), (-13.6, -18.3, -5.9)):
            for x in (5.4, 8.0):
                for i in range(6): tree('bush', s*x + R.uniform(-.1, .1), y0 + (y1 - y0)*i/5 + R.uniform(-.1, .1), z)
            for y in (y0, y1): tree('bush', s*6.7, y, z)
        for x, y in ((8., -44.8), (10.4, -43.6), (9., -42.9)): tree('pine', s*x, y, -10.1)
    for i in range(7): tree('bush', 15.9 + R.uniform(-.5, .5), 8.6 + i*1.75, -4.0)
    # tall clipped shrubs behind the west railing, one old tree with a white trunk, cypresses behind
    for y in (31.5, 35.5, 39., 43.5, 50.5, 55., 60.5): tree('cone', 13.4 + R.uniform(-.2, .4), y)
    tree('plane', 17.2, 31.); wood([(17., 34.), (38., 28.), (38., 60.), (17., 62.)], ['cypress', 'pine', 'cypress', 'olive', 'pine'], 16, 4.2)
    for x, y in ((28.5, 81.5), (30.2, 85.), (28.8, 89.5), (30.8, 93.), (29.2, 98.)): tree('cypress', x, y)
    # pines and cypresses under the east wall and on both sides of the stairs; olives in front
    wood([(-19.4, 50.), (-26., 50.), (-30., 112.), (-20., 112.)], ['pine', 'pine', 'cypress', 'pine'], 15, 4.); wood([(-27., 24.), (-26., 46.), (-36., 46.), (-39., 18.)], ['cypress', 'cypress', 'olive'], 11, 3.2); wood([(-20., -14.), (-38., -8.), (-38., -50.), (-16.5, -50.)], ['cypress', 'olive', 'olive', 'bush'], 24, 3.6); wood([(-22., -3.), (-34., 6.), (-37., -8.), (-21., -13.)], ['bush', 'oleander'], 10, 2.4)
    wood([(18., -4.), (34., -2.), (34., -50.), (17., -50.)], ['olive', 'olive', 'cone', 'bush', 'pine'], 24, 3.6); wood([(7., -54.), (22., -54.), (22., -104.), (7., -104.)], ['pine', 'pine', 'cypress'], 16, 5.); wood([(-7., -54.), (-22., -54.), (-22., -104.), (-7., -104.)], ['pine', 'cypress', 'pine'], 16, 5.)
    wood(O, ['olive', 'pine', 'olive', 'cypress', 'pine'], 34, 4.4)
    with open(os.path.join(HERE, 'ground.json'), 'w') as f: f.write('{"areas": [\n' + ',\n'.join('  ' + json.dumps(a) for a in areas) + '],\n "trees": [\n' + ',\n'.join('  ' + json.dumps(t) for t in trees) + ']}\n')
    la, lo = H.deg(0, 0); place = dict(piece='HighlandPark', lat=la, lon=lo, x=H.PLACE[0], y=H.PLACE[1], z=H.HEIGHT, turn=round(H.TURN, 1), looks=H.LOOKS, sure='photo', photo='https://president.az/en/articles/view/8221', instead_of=['OpenStreetMap way 1082409253 (cafe)', 'way 626399388 between its 5th and its last corner (wall)', 'way 220886585 (steps)', 'ways 626032963, 626033354, 626033791, 626033792 (steps)', 'way 32720414 north of 40.35662 (walk over the terrace)'])
    # how high the finished floors lie over the zero of the model: the ground of the map must stay under them, and meet them at their edges
    rect = lambda x, y0, y1: [(-x, y1), (x, y1), (x, y0), (-x, y0)]; flo = [('terrace', H.TERRACE, 0.), ('floor of the cafe', T.CAFE, H.CAFE['floor']), ('path and court, west', T.PATH_W, H.LOW), ('path, east', T.PATH_E, H.LOW)] + [(f'landing {i + 1}', rect(H.SIDE, b[1], b[2]), b[3]) for i, b in enumerate(H.WIDE)]; st = [b for b in H.BIG if b[0] == 'stairs']
    floors = [dict(name=n, up=round(z, 2), outline=[H.deg(*q) for q in P]) for n, P, z in flo] + [dict(name=f'big stairs, flight {i + 1}', up=round(b[3], 2), down_to=round(b[4], 2), outline=[H.deg(*q) for q in rect(4.5, b[1], b[2])]) for i, b in enumerate(st)] + [dict(name='foot of the big stairs', up=round(H.BIG[-1][3], 2), outline=[H.deg(*q) for q in rect(4.5, *H.BIG[-1][1:3])])]
    with open(os.path.join(HERE, 'places.json'), 'w') as f: f.write('[\n  ' + json.dumps(place) + '\n]\n')
    with open(os.path.join(HERE, 'floors.json'), 'w') as f: f.write('[\n' + ',\n'.join('  ' + json.dumps(q) for q in floors) + '\n]\n')
    print(len(areas), 'areas', len(trees), 'plants', len(floors), 'floors')
