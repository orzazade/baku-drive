"""Where every piece of Şah İsmayıl Xətai stands: writes station.json.   python3 metro-xetai/xetai_station.py
x along the platform (0 to 102), y = 0 the middle of the hall, z = 0 the floor of the platform. The hall between the pylons lies at x = 14.6 to 58.1; the escalators go up from there towards -x."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Station

LEN, FRONT, BACK, LOW, SLOPES = 4.875, 3, 9, 8.0, 19          # SLOPES times 2.5 m; the last two are XetaiArrive
s = Station('Şah İsmayıl Xətai', 'green', 102.); put, both = s.put, s.both; W, OUT = s.WALL, 5.92
A = x = FRONT*LEN
for k, l in (('EndEscalators', 1.2), ('Bay', 7.7), ('Bay', 7.7), ('Middle', 4.7), ('Middle', 4.7), ('Bay', 7.7), ('Bay', 7.7), ('EndArt', 2.1)): put('Xetai' + k, x); x += l
END = x
for x0, n in ((0., FRONT), (END, BACK)):
    for i in range(n): put('XetaiSide', x0 + i*LEN); put('XetaiSide', x0 + (i + 1)*LEN, turn=180)
s.tracks('XetaiWall', 6.)
for e in s.L: e['name'] = {'PlatformEdge': 'XetaiEdge'}.get(e['name'], e['name'])
put('XetaiFoot', A, turn=180); tx, tz = s.four('Xetai', A - LOW, SLOPES)

# ---- hall and platforms
for k, t in ((1, 0), (-1, 180)):
    for x in (13., 51., 89.): put('XetaiMap', x, k*(W - .0205), 1.36, t); put('XetaiName', x + k*.35, k*(W - .0205), 1.62, t)
    for x in (4., 10.5, 21., 27.5, 34., 40., 48., 62., 72., 82., 92., 98.): put('XetaiSeat', x, k*OUT, 0, t + 180)
    for x, q in ((0., 90), (102., 270)): put('TunnelClock', x, k*s.TRACK, 3.22, q); put('Camera', x, k*8.2, 2.62, q)
    for x in (22.6, 60., 94.): put('Bin', x, k*6.25)
    put('XetaiScreen' if k > 0 else 'XetaiScreen2', A + 12.6, k*2.12, 2.52, 90); put('XetaiScreen2' if k > 0 else 'XetaiScreen', A + 30.4, k*2.12, 2.52, 270)
put('SosPost', A + .9, 2.45, 0, 90); put('SosPost', END - .9, -2.0, 0, 270)

# ---- upstairs: x and y as in XetaiTop, which is turned round here
XC, RR, WAY = 1.65, 8.0, 4.48; T = lambda n, x, y, z=0., turn=0: put(n, tx - x, -y, tz + z, turn + 180); C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a)); ring = lambda n, a, z=0., d=.0: T(n, XC + (RR - d)*C(a), (RR - d)*S(a), z, a - 90)
OUTA, INA = -128.5, 51.5; T('XetaiTop', 0, 0); [T('XetaiWay', XC + (RR + .3)*C(a), (RR + .3)*S(a), 0, a) for a in (OUTA, INA)]
row = lambda t, d=2.6: (XC + d*C(INA) - t*S(INA), d*S(INA) + t*C(INA))
for i in range(8): T('XetaiTurnstile', *row(-3.0 + i*.84), 0, INA + 90)
for i in range(2): T('XetaiFence', *row(4.75 + i*1.6 - .75), 0, INA + 90); T('XetaiFence', *row(-5.9 - i*1.2), 0, INA + 90) if i else None
T('XetaiCell', *row(-4.15), 0, INA + 180)
for a, n, z in ((90, 'AdCity', .85), (106, 'AdFruit', .80), (122, 'AdSea', .85), (262, 'AdTea', .8), (300, 'AdBooks', .8)): ring(n, a, z, .05)
ring('StaffDoor', 24, 0, .02); ring('TicketMachine', 330, 0, .0); ring('TicketMachine', 339, 0, .0); ring('LineMap', 285, 1.15, .08)
for a in (80, 150, 215, 320): ring('Camera', a, 2.42, .01)
s.door('platform', 'from the low hall into the hall between the pylons', A, 0., 0., 0, 5.4, 3.0)
s.door('escalators top', 'from the round hall on to the escalators', tx, 0., tz, 0, 6.4, 2.5, square=True); s.door('escalators foot', 'from the slanting tunnel into the low hall', A - LOW, 0., 0., 0, 6.5, 3.70)
D = RR + .3 + WAY
s.door('street', 'from the pavilion into the round hall, on the map "1 (in)"', tx - XC - D*C(INA), -D*S(INA), tz, (INA + 180 + 180) % 360, 3.4, 2.7, square=True); s.door('street 2', 'the way out, on the map "1 (out)"', tx - XC - D*C(OUTA), -D*S(OUTA), tz, (OUTA + 360) % 360, 3.4, 2.7, square=True)
# from the map: the doors 5335900355 (in) and 11944792880 (out); the platform lies to the east of them; bearing 76.2 puts its middle where metro-list has it
if __name__ == '__main__': s.save(HERE, 'Xetai', tz, map=s.on_map({'street': (40.383058, 49.871954), 'street 2': (40.383267, 49.87208)}, 76.2))
