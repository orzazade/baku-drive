"""Where every piece of Cəfər Cabbarlı stands: writes station.json.   python3 metro-cabbarli/cabbarli_station.py
x along the platform (0 to 102), y = 0 the middle of the hall, z = 0 the floor of the platform. The hall between the pylons lies at x = 10.5 to 60; the escalators go up from there towards -x, the steps to 28 May towards +x."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Deep

LEN, FRONT, BACK, LOW, SLOPES = 5.25, 2, 8, 9.0, 10          # SLOPES times 2.5 m
s = Deep('Cəfər Cabbarlı', 'green', 102., 'Cabbarli'); put, both = s.put, s.both; W, OUT = s.WALL, 5.37
A = x = FRONT*LEN
for k, l in (('End', 1.2), *(('Bay', 7.7),)*6, ('EndSteps', 2.1)): put('Cabbarli' + k, x); x += l
END = round(x, 4)
for x0, n in ((0., FRONT), (END, BACK)):
    for i in range(n): put('CabbarliSide', x0 + i*LEN); put('CabbarliSide', x0 + (i + 1)*LEN, turn=180)
s.tracks('CabbarliWall', 6., 'CabbarliMouth'); s.edges('CabbarliEdge'); STONE = (12., 30., 48., 66., 84.)
for e in s.L:
    if e['name'] == 'CabbarliWall' and min(e['x'], e['x'] - (6. if e['y'] < 0 else 0)) in STONE: e['name'] = 'CabbarliWallStone'

# ---- the way down and the way to 28 May
put('CabbarliFoot', A, turn=180); tx, tz, pieces = s.slope(A - LOW, 0., SLOPES); [s.escalators.append(dict(step='EscalatorStep', y=y, every=.405, speed=.75, runs=r, pieces=pieces, start=[s.R(A - LOW), 0., 0.], turn=180)) for y, r in ((-2.06, 'down'), (0., 'up'), (2.06, 'up'))]
for i in range(SLOPES): [put('EscalatorTorch', A - LOW - 5. - 4.3301*(i + .02), y, .7679 + 2.5*(i + .02) + .87) for y in (-1.03, 1.03)]
put('CabbarliSteps', END); put('CabbarliTunnel', END + 5.6, 0, 1.5); put('CabbarliTunnel', END + 11.6, 0, 1.5)

# ---- hall and platforms
for k, t in ((1, 0), (-1, 180)):
    for x in STONE: put('CabbarliName' if k > 0 else 'CabbarliName2', x + 3., k*(W - .061), 1.72, t)
    for x in (3.2, 7.8, 17., 32.6, 48., 63., 72., 80., 88., 96.): put('CabbarliSeat', x, k*OUT, 0, t + 180)
    for x, q in ((0., 90), (102., 270)): put('TunnelClock', x, k*s.TRACK, 3.22, q); put('Camera', x, k*8.2, 2.62, q)
    for x in (24.4, 55.4, 92.): put('Bin', x, k*5.75)
put('SosPost', A + 2.7, 0., 0, 90); put('SosPost', END - 1.1, -1.85, 0, 270)

# ---- upstairs
s.top(tx, tz, 'CabbarliTop', (17.9, 8.5, 2.6, 2.25), both=True); s.gates(1, own=True, shift=True); s.end(1, 'Camera', s.WELL + .02, 4.9, tz + 2.6, 90); s.end(1, 'AdCity', s.WELL + 3., -8.49, tz + .72, 180); s.end(1, 'AdTea', s.WELL + 8., 8.49, tz + .9, 0)
s.door('platform', 'from the low hall into the hall between the pylons', A, 0., 0., 0, 4.4, 3.3); s.door('escalators top', 'from the hall on to the escalators', tx, 0., tz, 0, 6.4, 2.5); s.door('escalators foot', 'from the slanting tunnel into the low hall', A - LOW, 0., 0., 0, 6.5, 3.70)
s.door('may28', 'end of the tunnel towards 28 May; that station has its own end of the way, `cabbarli`', END + 17.6, 0., 1.5, 180, 6.2, 2.0, square=True)
if __name__ == '__main__': s.save(HERE, 'Cabbarli', tz, map=s.by_middle())
