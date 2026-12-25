"""Writes things.json: what stands loose on the ground of West Town, and what the ground is. Plain python3.

Places are in the grid of sites.py (u south-west, v north-west). `seen` says where a thing was read: satellite, photo, map or guess."""
from math import atan2, cos, degrees, hypot, radians, sin
import json, random
import sites as S

def turn_of(deg):
    """places.json's `turn` for a model whose own +X points `deg` from the u axis, against the clock seen from above."""
    return round((180 - S.GRID - deg) % 360, 2)

def spot(u, v):
    lat, lon = S.degrees_of(*S.world(u, v)); return dict(lat=lat, lon=lon)

models, trees, areas, walls = [], [], [], []
def put(model, u, v, deg=0., seen='satellite', check=True):
    models.append(dict(name=f'{model}{len(models) + 1:03}', model=model, **spot(u, v), turn=turn_of(deg), seen=seen, _=(u, v, check)))
def tree(kind, u, v, h, seen):
    trees.append(dict(kind=kind, **spot(u, v), height_m=round(h, 1), seen=seen, _=(u, v, True)))
def area(kind, pts, seen='satellite'):
    areas.append(dict(kind=kind, outline=[S.degrees_of(*S.world(*q)) for q in pts], seen=seen))
def box(u0, u1, v0, v1): return [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]     # against the clock seen from above

# --- the two yards between the long slabs: paved, planters along the edge, two gazebos and a slide (photo 73, satellite)
for d, end in ((0, -61), (-113.2, -75)):
    area('paving', box(60 + d, 73 + d, -113, end)); put('WestTownSlide', 66 + d, (end - 113)/2, 100, 'photo')
    put('WestTownGazebo', 66.3 + d, -104, 20, 'photo'); put('WestTownGazebo', 66.3 + d, end - 7, 0, 'photo')
    for v in (-108, end - 4): put('WestTownPlanter', 71.8 + d, v, 90)
    for v in (-107, (end - 113)/2, end - 7): put('WestTownPlanter', 61 + d + (.6 if d else 0), v, 90, 'photo')
    put('WestTownPlanter', 66.5 + d, end - 1, 0, 'photo')
    for v in (-99, end - 14): put('WestTownLamp', 60.6 + d + (.9 if d else 0), v, 90, 'photo')
    for v in (2.5, -2.5): put('WestTownBench', 70 + d, (end - 113)/2 + v, -90, 'guess')
# cars stand across the ends of the slabs
for u, n in ((-49, 1), (64.5, 1), (4, 1)):
    put('WestTownBays', u, -56.4 if u > 0 else -53.0, 180); area('parking', box(u - 7.5, u + 7.5, -59 if u > 0 else -55.5, -53.9 if u > 0 else -50.4))

# --- the three-cornered island before the second row
area('paving', [(-66, -44), (-67, -40), (-65, -36), (-42, -28.5), (0, -14.5), (0, -36), (-10, -45)])
put('WestTownGazebo', -46.6, -37.3, 0); put('WestTownPlanter', -62, -38.5, 90); put('WestTownRampRoof', -5.2, -29.4, 0, check=False)
for u, v in ((-62, -24.2), (-54.5, -22), (-47, -19.8)): put('WestTownPlanter', u, v, -17)
area('paving', [(-66, -26), (-66, -11), (-36, -11), (-36, -14.5)])

# --- the square before the second pair and the school
area('paving', [(58, -3), (56, 19), (83, 31), (87, -3)])
for u, v, a in ((68.5, .5, 0), (68.5, 4, 0), (64.5, 11, -17), (73.5, 14.6, -17), (78.2, 1, 90), (78.2, 8, 90)): put('WestTownPlanter', u, v, a)
put('WestTownBench', 73.5, 4, 90, 'guess'); put('WestTownBench', 73.5, 8, 90, 'guess')
tree('palm', 68.5, 7.4, 4.2, 'photo')
area('paving', box(38, 104, 31, 43))                                       # the school yard, behind its fence

# --- the yard of the towers: playground, gazebo, parking (photo from a balcony)
area('paving', box(-69, -11, 29.5, 47.5), 'photo'); area('playground', box(-52, -37, 36.5, 46.5), 'photo')
put('WestTownPlayground', -44.5, 41.5, 180, 'photo'); put('WestTownGazebo', -58.5, 36, 0, 'photo'); put('WestTownRoundPlanter', -66, 32.2, 0, 'photo')
for u in (-52, -43, -34, -25): put('WestTownPlanter', u, 30.6, 0, 'photo')
for u, v in ((-53.2, 44), ): put('WestTownPlanter', u, v, 90, 'photo')
put('WestTownBays', -61.5, 45, 180, 'photo'); area('parking', box(-69, -54, 42.5, 47.5), 'photo')
for u in (-48, -30): put('WestTownBench', u, 33, 180, 'photo')
for u in (-60, -38, -16): put('WestTownLamp', u, 28.6, 0, 'photo')
for u, v in ((-83, 8), (-83, 15)): put('WestTownPlanter', u, v, 90)
area('paving', box(-88, -80, 0, 22))
# lamps along the inner road
for u, v, a in ((-30, -14.8, -17), (-4, -5.2, -20), (100, 34, 10), (128, 36.5, 0), (30, -46, 0), (-20, -46, 0), (62, -46.5, 0), (84, -46, 0)):
    put('WestTownLamp', u, v, a, 'guess')

# --- by the gate: a bed with old trees, the playing field
area('lawn', [(118, 37.5), (118, 40.5), (121, 43), (146, 43), (146, 38)])
for u, v, h in ((124, 40.5, 4), (131, 40, 5), (138, 39.8, 7), (143, 41, 6)): tree('pine', u, v, h, 'satellite')
area('sport', [(110, 48.5), (112, 100), (131, 95), (150, 70), (160, 49)])
for u in (112.5, 114.5): tree('cypress', u, 100.5, 6, 'guess')
for u, v in ((126, 97), (130, 101), (120, 101.5)): tree('plane', u, v, 6, 'satellite')

# --- the strip of young pines between the estate and the main road
rnd = random.Random(5)
def strip(n, x0, x1, lo, hi, least, kinds):
    got = []; tries = 0
    while len(got) < n and tries < 20000:
        tries += 1; x = rnd.uniform(x0, x1); y = rnd.uniform(lo, hi)
        if all(hypot(x - a, y - b) > least for a, b in got): got.append((x, y))
    for x, y in got:
        u, v = S.grid(x, y); k = rnd.choice(kinds); tree(k, u, v, rnd.uniform(3.5, 7), 'satellite')
strip(26, 1289, 1322, 6086, 6107, 4.2, ['pine', 'pine', 'cypress']); strip(48, 1395, 1500, 6087, 6106, 4.0, ['pine', 'pine', 'cypress', 'bush'])
strip(12, 1322, 1395, 6100, 6107, 4.5, ['pine', 'cypress'])
area('lawn', [S.grid(*q) for q in ((1284, 6085), (1500, 6085), (1500, 6108), (1284, 6108))])
for x in range(1300, 1500, 28): put('WestTownLamp', *S.grid(x, 6109.5), 180 - S.GRID, 'photo')

# --- walls and fences
def wall(pts, h, kind, seen): walls.append(dict(kind=kind, height_m=h, line=[S.degrees_of(*S.world(*q)) for q in pts], seen=seen))
wall([(-97, -41), (-97.5, -118), (128, -121)], 2.6, 'stone', 'satellite')
wall([(-254, -43.5), (-205, -41), (-97, -39.8)], 2.4, 'stone', 'satellite')
wall([(128, -121), (125.5, -60)], 2.4, 'stone', 'satellite')
wall([(38, 30.5), (56, 20), (84, 31), (104, 38), (108, 47)], 1.5, 'stone foot, iron bars', 'photo')
wall([(84, 106), (125, 100.5), (133, 94), (135, 86), (146, 83), (150, 76), (166, 44), (170, 38)], 1.6, 'stone', 'satellite')

# --- the automatic barriers
barriers = []
def barrier(x, y, deg, arm, side, name, seen, estate=True):
    lat, lon = S.degrees_of(x, y)
    barriers.append(dict(name=name, lat=lat, lon=lon, drive_deg=round(deg % 360, 1), arm_m=arm, post_side=side, estate=estate, seen=seen))
IN = degrees(atan2(18.7, 34.1))                                            # the road under the arch, from the map
def beside(x, y, deg, off): a = radians(deg - 90); return x + off*cos(a), y + off*sin(a)
gate = (1164.9, 5907.3)
barrier(*beside(*gate, IN, 2.6), IN, 4.6, 'right', 'GateIn', 'place from the map (lift_gate); two arms, arm length and side are guessed')
barrier(*beside(*gate, IN + 180, 2.6), IN + 180, 4.6, 'right', 'GateOut', 'place from the map (lift_gate); two arms, arm length and side are guessed')
barrier(1138.7, 5966.4, 90, 4.5, 'right', 'LaneBehindSchool', 'map (lift_gate, locked), outside the wall; arm and side guessed', False)
barrier(1176.2, 6073.3, 30, 4.5, 'right', 'LaneFromMainRoad', 'map (lift_gate), outside the wall; arm and side guessed', False)

def inside(p, q):
    n = False
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
        if (b > p[1]) != (d > p[1]) and p[0] < (c - a)*(p[1] - b)/(d - b) + a: n = not n
    return n
def off_line(p, a, b):
    d = (b[0] - a[0], b[1] - a[1]); t = max(0, min(1, ((p[0] - a[0])*d[0] + (p[1] - a[1])*d[1])/(d[0]**2 + d[1]**2)))
    return hypot(p[0] - a[0] - t*d[0], p[1] - a[1] - t*d[1])

if __name__ == '__main__':
    feet = {n: [S.grid(*q) for q in S.corners(r, .4)] for n, r in {**S.houses, **S.others}.items()}
    osm = S.root.parents[1]/'target/westtown/osm.json'; roads = {}
    if osm.exists():
        for e in json.loads(osm.read_text())['elements']:
            if e['type'] == 'way' and e.get('tags', {}).get('highway') in ('service', 'residential', 'primary', 'secondary', 'tertiary'):
                roads[e['id']] = [S.grid((p['lon'] - 49.8425)*S.KX, (p['lat'] - 40.37)*S.KY) for p in e['geometry']]
    size = {'WestTownGazebo': 3.4, 'WestTownPlayground': 5, 'WestTownRoundPlanter': 2, 'WestTownPlanter': .7, 'WestTownBays': 0}
    bad = 0
    for e in models + trees:
        u, v, check = e.pop('_')
        if not check: continue
        for n, q in feet.items():
            if inside((u, v), q): print('IN A HOUSE', e.get('name', e.get('kind')), round(u), round(v), n); bad += 1
        flat = e.get('model') == 'WestTownBays'
        for n, line in roads.items():
            d = min(off_line((u, v), a, b) for a, b in zip(line, line[1:]))
            if not flat and d < 2.4 + size.get(e.get('model'), .3): print('ON A ROAD', e.get('name', e.get('kind')), round(u), round(v), n, round(d, 1)); bad += 1
    lamps = [dict(lat=e['lat'], lon=e['lon'], turn=e['turn'], height_m=5, kind='WestTownLamp', seen=e['seen']) for e in models if e['model'] == 'WestTownLamp']
    benches = [dict(lat=e['lat'], lon=e['lon'], turn=e['turn'], kind='WestTownBench', seen=e['seen']) for e in models if e['model'] == 'WestTownBench']
    loose = [e for e in models if e['model'] not in ('WestTownLamp', 'WestTownBench')]
    out = dict(barriers=barriers, trees=trees, lamps=lamps, benches=benches, models=loose, walls=walls, areas=areas)
    (S.root/'things.json').write_text('{\n' + ',\n'.join(f'"{k}": [\n' + ',\n'.join('  ' + json.dumps(e) for e in v) + '\n]' for k, v in out.items()) + '\n}\n')
    print({k: len(v) for k, v in out.items()}, 'wrong places:', bad)
