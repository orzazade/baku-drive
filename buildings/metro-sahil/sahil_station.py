"""Where every piece of Sahil stands: writes station.json.   python3 metro-sahil/sahil_station.py
x along the platform (0 to 102), y = 0 the middle of the hall, z = 0 the floor of the platform. The escalators come down at -x of the hall and go up towards -x."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Station

SIDE, FRONT, BACK, BAY, BAYS, ENDA, REST, LOW = 5.4171, 10, 4, 6.52, 3, 4.97, 1.65, 8.0
SLOPES = 15                       # times 2.5 m; the last two are SahilArrive
s = Station('Sahil', 'red', 102.); put, both = s.put, s.both; W = s.WALL
A = FRONT*SIDE; first = A + ENDA; last = first + BAYS*BAY; END = last + REST
for i in range(FRONT): put('SahilSide', i*SIDE); put('SahilSide', (i + 1)*SIDE, turn=180)
put('SahilEndEscalators', A); [put('SahilBay', first + i*BAY) for i in range(BAYS)]; put('SahilEnd', last)
for i in range(BACK): put('SahilSide', END + i*SIDE); put('SahilSide', END + (i + 1)*SIDE, turn=180)
s.tracks('SahilWall', 6.); BROWN = {2, 3, 4, 12, 13, 14}; own = {'PlatformEdge': 'SahilEdge'}
for e in s.L:
    e['name'] = own.get(e['name'], e['name'])
    if e['name'] == 'SahilWall' and int(round((e['x'] - (6. if e['turn'] else 0.))/6.)) in BROWN: e['name'] = 'SahilWallBrown'
put('SahilFoot', A, turn=180); comb = A - LOW; pieces = ['SahilSlopeFoot', *['SahilSlope']*(SLOPES - 2), 'SahilArrive', 'SahilSlopeHead']
bend = 2.5 - math.sqrt(2.5**2 - 1.25**2); t = math.tan(math.radians(30)); tx, tz = comb, 0.          # as in Station.slope, but SahilArrive is as long as two pieces
for k, (l, h) in zip(pieces, [(5.0, bend + .75*t)] + [(4.3301, 2.5)]*(SLOPES - 2) + [(8.6603, 5.0), (4.4, bend + .15*t)]): put(k, tx, 0, tz, 180); tx -= l; tz += h

# ---- platforms and hall
OUT, HALL = 5.92, 3.07
for k, t in ((1, 0), (-1, 180)):
    for x in (24.5, 77.5): put('SahilLines', x - k*.95, k*(W - .0205), .42, t); put('SahilName', x - k*.4, k*(W - .0205), 1.74, t)
    for x in (8.13, 29.8, 46.05, 91.2): put('SahilName', x, k*OUT, 1.70, t + 180)
    for x in (5.4, 13.5, 24.4, 35.2, 42., 51., 85.6, 96.4): put('SahilSeat', x, k*OUT, 0, t + 180)
    for x in (16.3, 38., 88.4): put('SahilPost', x, k*OUT, 0, t + 180)
    for x, q in ((0., 90), (102., 270)): put('SahilGreen', x, k*6.985, 0, q); put('TunnelClock', x, k*s.TRACK, 3.22, q); put('Camera', x, k*8.2, 2.62, q)
    for x in (2.2, 32.5, 99.8): put('Bin', x, k*6.25)
    for i, x in enumerate((first, first + BAY, first + 2*BAY)): put(('AdTea', 'AdSea', 'AdBooks')[(i + (k < 0)) % 3], x, k*HALL, .78, t)
    put('Camera', END, k*2.2, 2.55, 270)
for i, y, t in ((0, -2.25, 270), (0, 2.25, 90), (2, -2.25, 270), (2, 2.25, 90)): put('SahilScreen', first + i*BAY + 1.2, y, 2.70, t)
put('SahilExit', A + .003, 0, 3.10, 90); put('SahilScreens', comb + 2.6, 0, 2.62, 90)
for y in (-3.005, -1.56, 0., 1.56, 3.005): put('SahilBow', comb - 1.70, y)
# ---- upstairs: x and y as in SahilTop, which is turned round here
XC, RR, WAY0, WAYL = 1.65, 7.71, 8.01, 17.80; T = lambda n, x, y, z=0., turn=0: put(n, tx - x, -y, tz + z, turn + 180); ring = lambda n, a, z=0., d=.0: T(n, XC + (RR - d)*math.cos(math.radians(a)), (RR - d)*math.sin(math.radians(a)), z, a - 90)
T('SahilTop', 0, 0); T('SahilWay', XC, WAY0, 0, 90); T('SahilWayOut', XC, -WAY0, 0, -90)
KX, KY, KR, POSTS = 2.3, -.1, 5.6, 12
for i in range(POSTS): f = 133 - i*86/(POSTS - 1); T('SahilGateBack', KX + KR*math.cos(math.radians(f)), KY + KR*math.sin(math.radians(f)), 0, f + 90)
T('SahilCell', -2.55, 4.85, 0, 222); T('SahilFence', 6.45, 3.80, 0, -6)
for i in range(3): T('SahilFence', 2.3 + i*1.6, .75 + .02*i, 0, 0)
for y in (-3.005, -1.56, 0., 1.56, 3.005): T('SahilBow', -1.72, y)
for i, y in enumerate((2.34, .78, -.78, -2.34)):
    for d in ((-.715,) if i < 3 else ()) + ((.715,) if i else ()): T(f'SahilNumber{i + 1}', -1.826, y + d, .61, 90)
    if i in (0, 3): T(f'SahilNumber{i + 1}', -1.826, y + (.80 if i == 0 else -.80), .61, 90)
    T('SahilRules', -2.72, y + .546, .34, 0)
T('SahilFire', -2.6, 3.75); T('SahilScreens', -5.6, 0, 1.35 + .02, 90)
ring('SahilCabinet', 214, 0, .03); ring('SahilExit', 246, 1.75, .045); ring('StaffDoor', 40, 0, .02); ring('AdCity', 24, .62, .04); ring('AdFruit', 9, .55, .04); ring('AdCity', -7, .62, .04); ring('SahilArea', 122, 1.15, .03); ring('LineMap', -62, 1.15, .08)
for a in (35, 118, 236, -52): ring('Camera', a, 2.36, .01)
for k in (1, -1): T('TicketMachine', XC + 3.1*k, WAY0 + 6.385, 0, 0); T('AdFruit', XC + 4.285*k, -WAY0 - 3.3, .75, -90*k); T('AdCity', XC + 4.285*k, WAY0 + 3.3, .8, -90*k); T('AdSea', XC + 1.935*k, WAY0 + 11.5, .8, -90*k)
T('Bin', XC + 2.3, WAY0 + 6.1); T('Bin', XC - 2.3, -WAY0 - 6.1)
s.door('platform', 'from the low hall into the hall between the pillars', A, 0., 0., 0, 4.96, 2.7)          # first in the list: `spoil=door` of the check moves this one
s.door('escalators top', 'from the round hall on to the escalators', tx, 0., tz, 0, 6.4, 2.5, square=True); s.door('escalators foot', 'from the slanting tunnel into the low hall', comb, 0., 0., 0, 6.5, 3.70)
s.door('street', 'from the street through the ground floor of a house into the round hall, on the map "1 (in)"', tx - XC, -(WAY0 + WAYL), tz, 90, 4.0, 2.9, square=True); s.door('street 2', 'the way out, on the map "1 (out)"', tx - XC, WAY0 + WAYL, tz, 270, 4.0, 2.9, square=True)
for y, d in ((-2.34, 'down'), (-.78, 'down'), (.78, 'up'), (2.34, 'up')): s.escalators.append(dict(step='EscalatorStep', y=y, every=.405, speed=.75, runs=d, pieces=pieces, start=[s.R(comb), 0., 0.], turn=180))
# from the map: the doors 11760387618 (in) and 5158432039 (out). Who walks in has the escalators to the right (photo of the turnstiles), so +x looks to the north-east, towards 28 May
if __name__ == '__main__': s.save(HERE, 'Sahil', tz, map=s.on_map({'street': (40.371787, 49.844635), 'street 2': (40.37198, 49.844081)}, 24.53))
