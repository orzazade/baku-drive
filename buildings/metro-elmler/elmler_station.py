"""Where every piece of Elmlər Akademiyası stands: writes station.json, and ways.json (the three ways from the round hall to the street doors on the map).   python3 metro-elmler/elmler_station.py
x along the platform (0 to 102), y = 0 the middle of the hall, z = 0 the floor of the platform. The hall between the pylons lies at x = 23.9 to 73.3. Escalators at both ends: at +x up to the round hall in the house, at -x to a hall under the street."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Deep

LEN, FRONT, BACK, LOW, UPA, UPB = 52.6/11, 5, 6, 8.0, 24, 22          # UPA, UPB: times 2.5 m
XC, RR, DEPTH = 1.65, 8.0, 60.4
s = Deep('Elmlər Akademiyası', 'green', 102., 'Elmler'); put, both, R = s.put, s.both, s.R; W, OUT = s.WALL, 6.35
A = x = FRONT*LEN; M = []
for k, l in (('End', 1.6), *(('Bay', 6.6),)*7, ('End2', 1.6)):
    put('Elmler' + k, x)
    if k == 'Bay': M.append(x + 1.6); put('ElmlerLamp', x + 1.6, 0, 5.20)
    x += l
END = x
for x0, n in ((0., FRONT), (END, BACK)):
    for i in range(n): put('ElmlerSide', x0 + i*LEN); put('ElmlerSide', x0 + (i + 1)*LEN, turn=180)
s.tracks('ElmlerWall', 6., 'ElmlerMouth'); s.edges('ElmlerEdge')

# ---- both ways down. k = 1: towards -x, k = -1: towards +x
BEND = 2.5 - math.sqrt(2.5**2 - 1.25**2); T = math.tan(math.radians(30))
def down(x, k, pieces):
    """From the comb at x up: lays the pieces and three escalators, gives back x and z of the end of the landing."""
    x0, z = x, 0.; long = {'ElmlerSlopeFoot': (5.0, BEND + .75*T), 'ElmlerArrive': (8.6603, 5.0), 'ElmlerSlopeOpen': (4.4, BEND + .15*T), 'ElmlerSlopeHead': (4.4, BEND + .15*T)}
    for q in pieces: l, h = long.get(q, (4.3301, 2.5)); put(q, x, 0, z, 180 if k > 0 else 0); x -= k*l; z += h
    s.escalators += [dict(step='EscalatorStep', y=y, every=.405, speed=.75, runs=r, pieces=pieces, start=[R(x0), 0., 0.], turn=180 if k > 0 else 0) for y, r in ((-2.06, 'down'), (0., 'up'), (2.06, 'up'))]; return x, z
put('ElmlerFoot', A, turn=180); put('ElmlerFoot', END)
ax, az = down(END + LOW, -1, ['ElmlerSlopeFoot', *['ElmlerSlope']*(UPA - 2), 'ElmlerArrive', 'ElmlerSlopeOpen']); bx, bz = down(A - LOW, 1, ['ElmlerSlopeFoot', *['ElmlerSlope']*UPB, 'ElmlerSlopeHead'])

# ---- hall and platforms
for k, t in ((1, 0), (-1, 180)):
    for x in (15., 39., 63., 87.): put('ElmlerName' if k > 0 else 'ElmlerName2', x, k*(W - .001), 1.28, t)
    for x in (4.7, 17., 31.9, 45.1, 58.3, 71.5, 84.9, 94.): put('ElmlerSeat', x, k*OUT, 0, t + 180)
    for x, q in ((0., 90), (102., 270)): put('TunnelClock', x, k*s.TRACK, 3.22, q); put('Camera', x, k*8.2, 2.62, q)
    for x in (28.6, 54.9, 90.): put('Bin', x, k*6.75)
    for i in (0, 3, 6): put('ElmlerSign', M[i] + 1.2 + .85, k*3.86, 2.47, t)
put('ElmlerScreen', M[1] + 1.9, 2.15, 2.75, 90 if 0 else 270); put('ElmlerScreen', M[5] + 1.2, -2.15, 2.75, 90)
put('SosPost', A + 2.2, 0., 0, 90); put('SosPost', END - 1.2, 0., 0, 270)

# ---- the round hall at +x: its street doors stand where the map has them
P = {p['id']: p for p in next(q for q in json.load(open(os.path.join(HERE, '..', 'metro-list', 'stations.json')))['stations'] if q['name'] == s.name)['ways_in']['points']}; cx = ax + XC; C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a)); T_ = lambda n, x, y, z=0., turn=0: put(n, ax + x, y, az + z, turn); ring = lambda n, a, z=0., d=.0: T_(n, XC + (RR - d)*C(a), (RR - d)*S(a), z, a - 90); ways = []; DROP = az - DEPTH
for i, k in enumerate(('n14120427905', 'n14120427906', 'n5161326967')):
    u, v = P[k]['x'] + s.length/2 - cx, P[k]['y']; r, a = math.hypot(u, v), math.degrees(math.atan2(v, u)); ways.append(dict(door=k, angle=round(a, 3), length=round(r - RR - .3, 3))); T_(f'ElmlerWay{i + 1}', XC + (RR + .3)*C(a), (RR + .3)*S(a), 0, a); s.door('street' + ('' if i == 0 else f' {i + 1}'), ('way in "5 (in)"', 'way out "5 (out)"', 'door "5"')[i] + ' of the map', cx + u, v, DEPTH, (a + 180) % 360, 3.4, 3.4, square=True)
json.dump(dict(drop=round(DROP, 4), ways=ways), open(os.path.join(HERE, 'ways.json'), 'w'), indent=1); print('ways', ways, 'drop', round(DROP, 3)); T_('ElmlerTop', 0, 0); T_('ElmlerLamp', XC, 0, 5.2)
for i in range(8): T_('ElmlerTurnstile', XC + 1.6, -3.36 + i*.84, 0, 90 if 0 else 270)
for i in range(3): T_('ElmlerFence', XC + 1.6, 3.75 + i*1.3, 0, 90); T_('ElmlerFence', XC + 1.6, -5.4 - i*1.0, 0, 90) if i < 2 else None
T_('ElmlerCell', XC + 1.4, -4.45 + .0, 0, 90)
ring('TicketMachine', 68, 0, .0); ring('TicketMachine', 78, 0, .0); ring('LineMap', 30, 1.15, .08); ring('AdCity', 100, .85, .05); ring('AdFruit', 262, .80, .05); ring('AdBooks', 290, .8, .05); ring('StaffDoor', 8, 0, .02)
for a in (50, 160, 250): ring('Camera', a, 2.42, .01)

# ---- the second hall at -x
s.top(bx, bz, 'ElmlerHall', (17.9, 8.5, 2.6, 2.25), both=True); s.gates(1, own=True, shift=True); s.end(1, 'Camera', s.WELL + .02, 4.9, bz + 2.6, 90); s.end(1, 'AdCity', s.WELL + 3., -8.49, bz + .72, 180); s.end(1, 'AdTea', s.WELL + 8., 8.49, bz + .9, 0)
for d in s.doors[-2:]: d['name'] = {'street': 'street 4', 'street 2': 'street 5'}[d['name']]
for n, x, k, tx, tz in (('', END, -1, ax, az), (' 2', A, 1, bx, bz)):
    t = 180 if k < 0 else 0; s.door('platform' + n, 'from the low hall into the hall between the pylons', x, 0., 0., t, 5.6, 3.0); s.door('escalators top' + n, 'from the hall on to the escalators', tx, 0., tz, t, 6.4, 2.5); s.door('escalators foot' + n, 'from the slanting tunnel into the low hall', x - k*LOW, 0., 0., t, 6.5, 3.70)
if __name__ == '__main__': s.save(HERE, 'Elmler', az, map=s.by_middle())
