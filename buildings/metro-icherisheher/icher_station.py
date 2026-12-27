"""Where every piece of İçərişəhər stands: writes station.json.   python3 metro-icherisheher/icher_station.py
x along the platform (0 to 102), y = 0 the middle of the hall, z = 0 the floor of the platform. The escalators come down at -x of the hall and go up towards -x."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Station

SIDE, FRONT, BACK, BAY, BAYS, ENDA, REST, LOW, CEIL = 5.206, 6, 4, 5.91, 7, 4.21, 4.36, 7.2, 3.3293
SLOPES = 17                       # times 2.5 m; the last two are IcherArrive
s = Station('İçərişəhər', 'red', 102.); put, both = s.put, s.both; W = s.WALL
A = FRONT*SIDE; first = A + ENDA; last = first + BAYS*BAY; END = last + REST
for i in range(FRONT): put('IcherSide', i*SIDE); put('IcherSide', (i + 1)*SIDE, turn=180)
put('IcherEndEscalators', A); [put(f'IcherBay{i % 4 + 1}', first + i*BAY) for i in range(BAYS)]; put('IcherEnd', last)
for i in range(BACK): put('IcherSide', END + i*SIDE); put('IcherSide', END + (i + 1)*SIDE, turn=180)
for i in range(15): put('IcherCeiling', A + i*CEIL)
s.tracks('IcherWall', 6.); own = {'PlatformEdge': 'IcherEdge'}
for e in s.L:
    e['name'] = own.get(e['name'], e['name'])
    if e['name'] == 'IcherWall' and round(e['x']/6) in ((2, 3) if e['turn'] else (14, 15)): e['name'] = 'IcherWallPlain'          # 12 m near one end of each platform, for the map of the lines
put('IcherFoot', A, turn=180); comb = A - LOW; pieces = ['IcherSlopeFoot', *['IcherSlope']*(SLOPES - 2), 'IcherArrive', 'IcherSlopeHead']
bend = 2.5 - math.sqrt(2.5**2 - 1.25**2); t = math.tan(math.radians(30)); tx, tz = comb, 0.          # as in Station.slope, but IcherArrive is as long as two pieces
for k, (l, h) in zip(pieces, [(5.0, bend + .75*t)] + [(4.3301, 2.5)]*(SLOPES - 2) + [(8.6603, 5.0), (4.4, bend + .15*t)]): put(k, tx, 0, tz, 180); tx -= l; tz += h

# ---- platforms and hall
OUT, HALL, HALF, GAP = 5.92, 3.17, 1.70, 1.255
mid = lambda i: first + i*BAY          # middle of pillar i, 0 to 7
for k, t in ((1, 0), (-1, 180)):
    for i in range(8): put('IcherBench', mid(i), k*OUT, 0, t + 180)
    for x in (SIDE*1.5, SIDE*4.5, END + SIDE*1.5): put('IcherBench', x, k*OUT, 0, t + 180)
    put('IcherLines', 90. - 1.3 if k > 0 else 12. + 1.3, k*(W - .0125), 0, t)
    for x in (21., 51., 81.): put('IcherName', x, k*(W - .0125), 1.02, t)
    for x, q in ((0., 90), (102., 270)): put('TunnelClock', x, k*s.TRACK, 3.22, q); put('Camera', x, k*8.2, 2.62, q)
    for x in (3.2, 98.8): put('Bin', x, k*6.25)
    put('LineMap', SIDE*2.6, k*(OUT + .02), 1.05, t + 180); put('IcherLeaf', END - .05, k*2.92, 0, 270)
put('SosPost', mid(5), 0, 0, 90); put('IcherKiosk', mid(5) + .4, -HALL + .45, 0, 180); put('IcherInfo', mid(5) - 1.50, -HALL - .02, 1.62, 90)
put('IcherLeaf', mid(3) + BAY/2 - .62, -HALL - .10, 0, 0); put('IcherLeaf', mid(3) + BAY/2 + .62, -HALL - .10, 0, 180)
for x in (A + 2.2*CEIL, A + 7*CEIL, A + 12*CEIL): put('IcherScreen', x, 0, 2.62, 90)
put('IcherExit', A + .3, 0, 2.75, 90)
# ---- upstairs: x and y as in IcherTop, which is turned round here
T = lambda n, x, y, z=0., turn=0: put(n, tx - x, -y, tz + z, turn + 180); XE = 15.3
for n in ('IcherTop', 'IcherGlass', 'IcherPorch'): T(n, 0, 0)
for i in range(8): T('IcherTurnstile', 4.6, -4.1 + i*.98, 0, 90)
T('IcherCell', 4.75, 5.35, 0, -90); T('IcherDrum', 2.0, -6.4); T('IcherDrum', 5.9, 8.4); T('IcherHydrant', -4.4, -5.75, 0, 90)
for i in range(3): T('IcherFence', 4.6, -4.55 - i*1.6, 0, -90)
T('IcherWallScreen', -7.40, 0, 1.95, 90); T('Bin', 7.1, 5.3); T('Camera', -4.42, -4.2, 3.9, 90); T('Camera', -4.42, 4.2, 3.9, 90)
s.door('platform', 'from the low hall into the hall between the pillars', A, 0., 0., 0, 6.0, 2.5)          # first in the list: `spoil=door` of the check moves this one
s.door('escalators top', 'from the hall under the glass on to the escalators', tx, 0., tz, 0, 6.4, 2.5, square=True); s.door('escalators foot', 'from the slanting tunnel into the low hall', comb, 0., 0., 0, 6.5, 3.70)
s.door('street', 'the front door of the glass pyramid, on the map node 5158426525', tx - XE, 0., tz, 0, 2.4, 2.3, square=True)
for y, d in ((-2.06, 'down'), (0., 'up'), (2.06, 'up')): s.escalators.append(dict(step='EscalatorStep', y=y, every=.405, speed=.75, runs=d, pieces=pieces, start=[s.R(comb), 0., 0.], turn=180))
# from the map: the front door 5158426525 in the south-west side of the glass. Through it one looks straight at the escalators (photo of the porch), so they go down to the north-east, towards Sahil
if __name__ == '__main__': s.save(HERE, 'Icherisheher', tz, map=s.on_map({'street': (40.36592, 49.831541)}, 63.))
