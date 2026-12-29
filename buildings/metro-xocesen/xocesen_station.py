"""Where every piece of Xocəsən stands: writes station.json.   python3 metro-xocesen/xocesen_station.py
x along the platform (0 to 144), y = 0 its middle, z = 0 its floor and the street. One track, at y = -4.45. The way out goes through the wall at x = 72: down 4.5 m, 36 m of passage under the yard, up again to the hall at the street."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Modern

L, MID, EDGE, TRACK, WALL, DEEP = 144., 72., 3.0, 4.45, 3.2, 4.5; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}
s = Modern('Xocəsən', 'purple', L, 'Xocesen', EDGE); s.KIND = 'open'; put = s.put
for i in range(24): put('XocesenEdge', i*6. + 6., -EDGE, 0, 180)
for i in range(24):
    if i not in (11, 12): put('XocesenBay', i*6.)
put('XocesenGate', 66.); put('XocesenEnd', L); put('XocesenEnd2', 0.)
OUT = 20.; n = round((L + 2*OUT)/10)
for i in range(18): put('TrackOpenBend', -18. + 10*i + 10., -TRACK, 0, 180)
s.rows.append({'y': -TRACK, 'edge': -EDGE, 'from': 0., 'to': L, 'ends': (-18., 162.), 'travel': 1})

# the way out: u runs from the platform to the street (+y), v to the left of it (-x)
def out(name, u, v=0., z=0., t=0): put(name, MID - v, WALL + .36 + u, z, t + 90)
def flight(piece, u, turned, name, runs):
    """turned: it climbs back towards the platform; u: where its foot lies."""
    t = T[piece]; k = -1 if turned else 1; out(piece, u, 0, -DEEP, 180 if turned else 0); s.escalators.extend(dict(step='EscalatorStep', y=s.R(y), every=.405, speed=.5, runs=d, pieces=[piece], start=[MID, s.R(WALL + .36 + u), -DEEP], turn=270 if turned else 90) for y, d in zip(t['lanes'], runs))
    for a, w, z, h in ((('run top 1' if turned else 'escalators top'), t['length'], 0., 2.7), (('run foot 1' if turned else 'escalators foot'), 1., -DEEP, 2.5)): s.door(a, ('top' if 'top' in a else 'foot') + (' of the escalators at the platform' if turned else ' of the escalators at the street'), MID, WALL + .36 + u + k*w, z, 270, 4.4 if h > 2.6 else 3.8, h, square=True)
ROOM, F = 5.3, T['XocesenDown']['length']; A = ROOM + F; B = A + 36.; C = B + T['XocesenUp']['length']
out('XocesenRoom', 0., 0., 0., -90); flight('XocesenDown', A, True, 1, ('up', 'down')); [out('XocesenPassage2' if i % 2 else 'XocesenPassage', A + 12*i, 0, -DEEP) for i in range(3)]; flight('XocesenUp', B, False, 2, ('down', 'up')); out('XocesenHall', C)
s.door('platform', 'from the room at the way down to the platform', MID, WALL + .18, 0, 270, 5.2, 2.9, square=True); s.door('street', 'from the street into the hall with the turnstiles', MID, WALL + .36 + C + 20.18, 0, 270, 2.6, 2.25, square=True)
for i in range(6): out('XocesenTurnstile', C + 10., -2.72 + i*.84, 0, 90)
for i in range(5): out('XocesenTurnstile', C + 10., 3.75 + i*.84, 0, 90)
out('XocesenCell', C + 9.8, -5.6, 0, 270); out('XocesenFence', C + 10., -8.4, 0, 90); out('Bin', C + 17., 6.5); out('LineMap', C + 14.8, -8.49, 1.0, 180); [out('TicketMachine', C + q, -8.49, 0, 180) for q in (12.6, 13.7)]; out('XocesenExit', C + 1.4, 0, 2.30, 270); out('Camera', C + .32, 3.6, 3.0, 90); out('AdFruit', C + 5., 8.49, .72, 0); out('AdCity', C + 15., 8.49, .72, 0)
for x in (18., 42., 102., 126.): put('XocesenName', x, WALL - .006, 1.48)
for x in (6., 30., 60., 84., 114., 138.): put('XocesenSeat', x - 1.6, WALL - .42)
for x in (27., 57., 87., 117.): put('XocesenLed', x, -1.2, 2.62, 90)
put('SosPost', 90., 2.6, 0, 0); put('Bin', 64.2, 2.7); put('Bin', 80.2, 2.7); put('Camera', .02, 1.5, 3.1, 90); put('Camera', L - .02, 1.5, 3.1, 270); put('TunnelClock', L, -1.3, 2.75, 270); put('TunnelClock', 0., -1.3, 2.75, 90)
if __name__ == '__main__':
    m = s.by_middle(); b = math.radians(m['turn']); d = TRACK          # the point in metro-list lies on the track
    m.update(lat=round(m['lat'] + d*math.sin(b)/s.KY, 7), lon=round(m['lon'] - d*math.cos(b)/s.KX, 7), note='place of x = 0, y = 0; turn: compass bearing of +x, y runs to the left of it. The point of the map lies on the track, 4.45 m beside the middle of the platform. Platform and hall are level with the street'); s.save(HERE, 'Xocesen', 0., map=m)
