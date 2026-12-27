"""Where every piece stands: writes places.json and ground.json beside this file.    python3 martyrs-lane/spots.py
Metres of the game grid: x to the east from 49.8425, y to the north from 40.37. Lines from OpenStreetMap (ODbL), sides and order from photos."""
import json, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); sin, cos, rad = math.sin, math.cos, math.radians; COMMONS = 'https://commons.wikimedia.org/wiki/File:'
deg = lambda x, y: [round(40.37 + y/111041.76, 7), round(49.8425 + x/84931.25, 7)]
az = lambda x, y: math.degrees(math.atan2(x, y)) % 360
spots, areas, trees = [], [], []
LANE, STAIR, TOWER, TERR = (COMMONS + n for n in ('A_long_walk_to_the_cenotaph_housing_the_eternal_flame_(36234094154).jpg', 'Trip_to_Azerbaijan_(2014-09-25)_05.jpg', 'Shahidlar_Monument,_Baku_02.jpg', 'Shahidlar_Monument,_Baku_01.jpg'))
TURK, BRIT, SIGN = COMMONS + 'Türk_Şəhidləri_abidəsi_-_panoramio.jpg', COMMONS + 'Memorial_anglichanam.JPG', COMMONS + "Entrance_of_Martyrs'_Lane.JPG"
KHO, JAN, TES = 'https://az.wikipedia.org/wiki/Fayl:Xocali_soyqirimi_abide.jpg', COMMONS + '20_yanvar_abidəsi.jpg', COMMONS + 'Nikola_Teslanın_heykəli.jpg'


def put(piece, x, y, looks, photo, sure='likely'): la, lo = deg(x, y); spots.append(dict(piece=piece, lat=la, lon=lo, looks=round(looks % 360, 1), sure=sure, photo=photo))


# ---- the walk: s metres from the entrance along its middle line, t to the side (+ towards the sea, - up the hill). Bend at 156.4, end of the walk at 286.6.
A, B, C = (-1303.9, -1350.), (-1203.3, -1469.7), (-1119.5, -1569.4); BEND, SEA = 156.4, 50.
def on(s, t):
    P, Q, s = (A, B, s) if s < BEND else (B, C, s - BEND); L = math.dist(P, Q); u = (Q[0] - P[0])/L, (Q[1] - P[1])/L; return P[0] + u[0]*s - u[1]*t, P[1] + u[1]*s + u[0]*t


for k, i in zip('GSSGCCSGCCSSGCG', range(15)): put({'S': 'LaneWall', 'C': 'LaneWallClose', 'G': 'LaneWallGrass'}[k], *on(164 + i*8, -4.1), SEA, LANE, 'photo')
for s in (160, 280): put('LaneWallEnd', *on(s, -4.1), SEA, LANE)
for a, b, sure in ((8, 152, 'likely'), (160, 280, 'photo')):
    for i in range((b - a)//4): put('BenchWall', *on(a + 2 + i*4, 4.1), SEA + 180, LANE, sure)
    for s in (a, b): put('BenchEnd', *on(s, 4.1), SEA + 180, LANE)
for i in range(22): put('LaneLamp', *on(14 + i*12.5 + (4 if 150 < 14 + i*12.5 < 158 else 0), 4.75), 320, LANE, 'photo' if i > 11 else 'likely')

# ---- steps: from the end of the walk up the hill (43 steps) and down to the sea side, and at the entrance
def flight(p, q, n, looks_down_to_p, photo, sure='likely'):
    L = math.dist(p, q); u = (q[0] - p[0])/L, (q[1] - p[1])/L; f = az(-u[0], -u[1]) if looks_down_to_p else az(*u)
    for i in range(n): put('LaneSteps', p[0] + u[0]*(L - 6.94*n)/2 + u[0]*6.94*(i + .5), p[1] + u[1]*(L - 6.94*n)/2 + u[1]*6.94*(i + .5), f, photo, sure)
flight(on(287, -4), (-1130.7, -1578.9), 2, True, STAIR, 'photo'); flight((-1134., -1580.2), (-1147.7, -1585.5), 2, True, STAIR); flight(on(286.5, 4), (-1101.9, -1553.7), 3, False, TERR); flight((-1310.7, -1340.9), A, 1, True, SIGN)

# ---- the terrace with the tower
put('EternalFlame', -1094, -1600, 320, TOWER, 'photo'); put('EternalFlameFire', -1094, -1600, 320, TOWER, 'photo'); MID = -1101., -1592.
def along(line, step):
    d = [0.]
    for p, q in zip(line, line[1:]): d.append(d[-1] + math.dist(p, q))
    out = []
    for i in range(int(d[-1]/step + .35) + 1):
        s = min(i*step, d[-1] - 1e-6); k = next(k for k in range(len(d) - 1) if d[k + 1] > s); f = (s - d[k])/(d[k + 1] - d[k]); out.append(tuple(a + (b - a)*f for a, b in zip(line[k], line[k + 1])))
    return out
RING = [(-1130.6, -1583.9), (-1123.7, -1591.9), (-1113.7, -1601.8), (-1108.9, -1606.3), (-1104.3, -1610.), (-1099.2, -1610.3), (-1094.1, -1610.2), (-1089.5, -1607.2), (-1084.8, -1603.), (-1081.4, -1598.), (-1080.5, -1593.1), (-1081.9, -1586.3), (-1083.9, -1582.7)]; SIDE = [(-1086.8, -1574.1), (-1092, -1571.7), (-1097.1, -1568.9), (-1103.7, -1561.6)]
for line, sure in ((RING, 'photo'), (SIDE, 'likely')):
    q = along(line, 3.98); turn = []
    for a, b in zip(q, q[1:]):
        m = (a[0] + b[0])/2, (a[1] + b[1])/2; f = az(b[1] - a[1], a[0] - b[0]); f += 180*((MID[0] - m[0])*sin(rad(f)) + (MID[1] - m[1])*cos(rad(f)) < 0); put('TerraceWall', *m, f, TERR, sure); turn.append(f)
    for i, p in enumerate(q): a, b = turn[max(i - 1, 0)], turn[min(i, len(turn) - 1)]; put('TerracePier', *p, a + ((b - a + 180) % 360 - 180)/2, TERR, sure)

# ---- memorials. local(): a spot measured from a piece that looks to `f`; x to its right hand, y to its back
def local(x0, y0, f, x, y): s, c = sin(rad(f)), cos(rad(f)); return x0 - x*c - y*s, y0 + x*s - y*c
T = -1232, -1345, 321.; put('TurkishMemorial', *T, TURK, 'photo')
for i in range(10): put(('FlagAzerbaijan', 'FlagTurkey')[i % 2], *local(*T, (i - 4.5)*1.55, 4.6 - .03*(i - 4.5)**2), T[2], TURK, 'photo')
for x, y, r in [(x, 5.8, 0) for x in (-6, -2, 2, 6)] + [(-9.6, y, -90) for y in (3.6, -.4)] + [(9.6, y, 90) for y in (3.6, -.4)]: put('TurkishWall', *local(*T, x, y), T[2] + r, TURK)
put('BritishMemorial', -1177, -1409, 230, BRIT)
G = *on(-13, -9), 320.; put('AlleySign', *G, SIGN); put('TorchColumn', *local(*G, -9, 4), G[2], SIGN); put('TorchFire', *local(*G, -9, 4), G[2], SIGN); put('FlagAzerbaijan', *local(*G, -5, 3), G[2], SIGN)
put('KhojalyMother', 2670, 1443, 171, KHO, 'likely'); put('TeslaMonument', 421, 1218, 162, TES, 'likely')
put('GorgudBook', 359, 2525, 340, COMMONS + 'Памятник_«Китаби-Деде_Горгуд».jpg'); J = -3013, 3752; put('JanuaryGroup', *J, 98, JAN); q = along([(J[0] + x, J[1] + y) for x, y in ((-10.4, 17), (-12.4, 5), (-12.4, -3), (-10.4, -10), (-5.6, -18))], 5.97)
for a, b in zip(q, q[1:]): put('JanuaryWall', (a[0] + b[0])/2, (a[1] + b[1])/2, az(a[1] - b[1], b[0] - a[0]) if (a[1] - b[1]) > 0 else az(b[1] - a[1], a[0] - b[0]), JAN)

# ---- the ground: only what photos or the map lines show
def area(kind, name, paving, line): areas.append(dict(kind=kind, name=name, **({'paving': paving} if paving else {}), outline=[deg(*p) for p in line]))
def strip(a, b, t0, t1): s = [a] + ([BEND - .01, BEND + .01] if a < BEND < b else []) + [b]; return [on(x, t0) for x in s] + [on(x, t1) for x in reversed(s)]
area('plaza', 'walk of the alley, entrance to the bend', 'slab', strip(0, BEND, -4.3, 4.3)); area('plaza', 'walk of the alley along the wall', 'slab', strip(BEND, 286.6, -2.9, 4.3))
area('plaza', 'terrace of the eternal flame', 'slab', [on(286.6, -2.9)] + [on(286.6, 4.3)] + [(-1103.7, -1561.6), (-1097.1, -1568.9), (-1092, -1571.7), (-1086.8, -1574.1)] + RING[::-1])
area('plaza', 'Turkish memorial', 'slab', [local(*T, x, y) for x, y in ((-9.6, 5.8), (9.6, 5.8), (9.6, -6.5), (-9.6, -6.5))])
area('lawn', 'lawn north of the walk', None, [(-1228.8, -1316.2), (-1200.5, -1348.5), (-1195.4, -1344.1), (-1223.7, -1311.7)])
area('plaza', 'round the 20 January monument', 'granite', [(J[0] + x, J[1] + y) for x, y in ((-28, 42), (1, 33), (17, -21), (0, -51), (-7, -48), (5, -26), (-6, -19), (-11, -10), (-13, -3), (-13, 5), (-11, 18), (-33, 27))])
r = random.Random(5)
for i in range(16): x, y = on(162 + i*7.6 + r.uniform(-1.4, 1.4), -8.6 + r.uniform(-1.3, 1.)); trees.append(('pine', x, y))
for i in range(19): x, y = on(161 + i*6.4 + r.uniform(-.5, .5), 6.9 + r.uniform(-.3, .3)); trees.append(('cypress', x, y))
trees = [dict(kind=k, lat=deg(x, y)[0], lon=deg(x, y)[1]) for k, x, y in trees]


def save(name, text):
    with open(os.path.join(HERE, name), 'w') as f: f.write(text)
if __name__ == '__main__':
    J = lambda L: ',\n'.join('  ' + json.dumps(x, ensure_ascii=False) for x in L)
    save('places.json', '[\n' + J(spots) + '\n]\n'); save('ground.json', '{"areas": [\n' + J(areas) + '\n],\n"trees": [\n' + J(trees) + '\n]}\n'); print(len(spots), 'places,', len(areas), 'areas,', len(trees), 'trees')
