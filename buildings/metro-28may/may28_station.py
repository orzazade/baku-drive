"""Where every piece of 28 May stands: writes station.json.   python3 metro-28may/may28_station.py
x along the platform (0 to 102), y = 0 the middle of the hall, z = 0 the floor of the platform. Escalators at -x, Cəfər Cabbarlı at +x."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Station

A, ENDA, BAY, BAYS, ENDB, SIDE, LONG, LOW = 22.8, 5.95, 8.1, 6, 7.55, 5.7, 6., 8.7
SLOPES = 15                       # times 2.5 m
s = Station('28 May', 'red', 102.); put, both = s.put, s.both; W = s.WALL
for i in range(4): put('May28Side', i*SIDE); put('May28Side', (i + 1)*SIDE, turn=180)
put('May28EndEscalators', A); first = A + ENDA; [put('May28Bay', first + i*BAY) for i in range(BAYS)]; last = first + BAYS*BAY; put('May28End', last); far = last + ENDB
for i in range(3): put('May28Side', far + i*SIDE); put('May28Side', far + (i + 1)*SIDE, turn=180)
for i in range(2): put('May28Long', far + i*LONG)
steps = far + 2*LONG; put('May28Steps', steps); s.tracks()
put('May28Foot', A, turn=180); comb = A - LOW; tx, tz, pieces = s.slope(comb, 0., SLOPES, 'EscalatorFoot4', 'EscalatorMiddle4', 'EscalatorHead4', ('EscalatorOpen4', 'EscalatorOpen4')); put('May28Top', tx, 0, tz, 180); up = lambda x: tx - x
# platforms
for k, t in ((1, 0), (-1, 180)):
    for x in (9., 34., 59., 84.): put('May28Name', x, k*(W - .001), 1.66, t)
    for x in (12.5, 62.5): put('May28Lines', x + k*2.2, k*(W - .001), 1.02, t)
    for i, x in enumerate((4., 19., 23., 27.5, 38.5, 43., 47.5, 52., 70., 74.5, 79., 89., 93.5, 98.)): put(('AdTea', 'AdSea', 'AdBooks')[(i + (k < 0)) % 3], x, k*(W - .001), .62, t)
    for i in range(BAYS + 1): put('May28Pillar', first + i*BAY - k*.45, k*6.052, 1.50, 180 if k > 0 else 0)
    for x in (3., 8., 90., 96.): put('Bench', x, k*6.10, 0, 180 if k > 0 else 0)
    for x in (5.6, 93.): put('LineMap', x, k*6.052, 1.15, 180 if k > 0 else 0)
    for x in (1.1, 21., 86.5, 100.9): put('Bin', x, k*6.35)
    put('SosPost', 88., k*6.25, 0, 180 if k > 0 else 0)
    put('TunnelClock', 0., k*s.TRACK, 3.22, 90); put('TunnelClock', 102., k*s.TRACK, 3.22, 270); put('StaffDoor', 0., k*7.3, 0, 90); put('StaffDoor', 102., k*7.3, 0, 270); put('Camera', 0., k*8.3, 2.4, 90); put('Camera', 102., k*8.3, 2.4, 270)
# hall
put('May28Exit', A + .004, 0, 3.50, 90); [put('May28Screen', first + i*BAY, y, 2.86, t) for i, y, t in ((1, -2.0, 270), (1, 2.0, 90), (4, -2.0, 270), (4, 2.0, 90))]
for k in (1, -1): put('Camera', A, k*2.86, 2.35, 90); put('SosPost', far + 2.4, k*2.75, 0, 0 if k > 0 else 180); [put(n, far + x, k*3.348, .24, 0 if k > 0 else 180) for n, x in (('AdCity', 4.6), ('AdFruit', 6.5))]
put('May28Board', steps + 9.8, 0, 2.55, 270); [put('StaffDoor', steps + 9.8, y, 1.5, 270) for y in (1.95, -1.95)]
put('May28Booth', comb + 2.6, -.75, 0, 90); [put('QueuePost', comb + 3.4 + i*1.1, .05) for i in range(3)]; [put('Barrier', comb + 1.1, y, 0, 0) for y in (-3.0, 3.0)]
# upstairs: eight gates out (across the hall), eight in (along the row of columns)
gx = 7.0
for i in range(8): put('Turnstile', up(gx), 4.35 - .9*i, tz, 270); put('TurnstileBack', up(-.5 + .9*i), -4.6, tz, 180)
put('TurnstileEnd', up(gx), 4.35 - .9*8, tz, 270)
[put('GlassFence', up(x), 4.6, tz, 180) for x in (-.44, 1.42, 3.28, 5.14)]; [put('Barrier', up(x), y, tz, t) for x, y, t in ((-.62, 4.0, 90), (-.72, -3.95, 90), (1.6, 1.9, 90), (1.6, -1.9, 90), (3.0, 2.2, 90), (3.0, -2.2, 90))]
put('May28Booth', up(8.1), 4.95, tz, 90); put('May28Booth', up(-1.7), -5.3, tz, 180)
[put('TicketMachine', up(x), -13.79, tz, 180) for x in (-4.0, -2.9, 5.2)]; [put('LineMap', up(x), y, tz + 1.0, t) for x, y, t in ((-6.9 - 4.6, -13.79, 180), (16.1, -13.79, 180))]
put('May28Rules', up(4.2), 0, tz + 3.3, 90)
[put('Bin', up(17.3), y, tz) for y in (-3.4, 3.4)]; put('May28Area', up(18.4) + .24, 2.3 - 2.3, tz + 1.2, 90)
s.door('street', 'from the station square into the hall; exit 1 of the metro', up(18.4), 6.9, tz, 0, 2.20, 2.30); s.door('street 2', 'the second doorway of the same front, on the map "1 (in)"', up(18.4), -6.9, tz, 0, 2.20, 2.30)
s.door('escalators top', 'from the hall into the pit of the escalators', tx, 0., tz, 0, 6.6, 3.73); s.door('escalators foot', 'from the slanting tunnel into the low hall', comb, 0., 0., 0, 6.6, 3.73); s.door('platform', 'from the low hall into the hall between the pillars', A, 0., 0., 0, 4.96, 3.2)
s.door('cabbarli', 'end of the passage towards the station Cəfər Cabbarlı; its own corridor joins here', steps + 13.6, 5.65, 1.95, 0, 2.90, 2.40, square=True)
for y, d in ((-2.325, 'down'), (-.775, 'down'), (.775, 'up'), (2.325, 'up')): s.escalators.append(dict(step='EscalatorStep', y=y, every=.405, speed=.75, runs=d, pieces=pieces, start=[s.R(comb), 0., 0.], turn=180))
s.save(HERE, 'May28', tz, map=s.on_map({'street': (40.379766, 49.848633), 'street 2': (40.379831, 49.849075)}, 340.1), way_on='ten steps and three more lead from the hall to `cabbarli`, 1.95 m above the platform')
