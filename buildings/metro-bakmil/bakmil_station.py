"""Where every piece of Bakmil stands: writes station.json.   python3 metro-bakmil/bakmil_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor and that of the hall. One track, at y = -3.95. The hall lies beside the platform (x 18 to 84), its doors to the outer stairs at x = 51; the street is 3.5 m lower."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Modern

L, MID, EDGE, TRACK, DOWN = 102., 51., 2.5, 3.95, 3.5
s = Modern('Bakmil', 'red', L, 'Bakmil', EDGE); s.KIND = 'open'; put = s.put
for i in range(17):
    x = 6.*i; put('BakmilEdge', x + 6., -EDGE, 0, 180); put('BakmilGate' if i in (10, 12) else 'BakmilBay', x)
    put({8: 'BakmilRoomFront', 9: 'BakmilRoomPath', 10: 'BakmilRoomGate', 6: 'BakmilRoomMid', 7: 'BakmilRoomMid'}.get(i, 'BakmilRoom'), x)
put('BakmilEnd', L); put('BakmilEnd2', 0.); put('BakmilGreen', 18.); put('BakmilGreen', 84.); put('BakmilPortal', MID); put('BakmilStairs', MID)
for i in range(14): put('TrackOpenBend', -19. + 10*i + 10., -TRACK, 0, 180)
s.rows.append({'y': -TRACK, 'edge': -EDGE, 'from': 0., 'to': L, 'ends': (-19., 121.), 'travel': 1})
s.door('platform', 'from the hall to the platform', 63., 2.5, 0, 270, 2.3, 2.2, square=True); s.door('platform 2', 'from the hall to the platform, the second doors', 75., 2.5, 0, 270, 2.3, 2.2, square=True); s.door('street', 'from the landing of the outer stairs into the hall', MID, 10.1, 0, 270, 2.3, 2.2, square=True)

# the hall: cell and turnstiles across it at x = 57, the paid side lies towards +x
put('BakmilCell', 57., 3.68, 0, 270)
for i in range(6): put('BakmilTurnstile', 57., 5.30 + i*.84, 0, 270)
for x in (54., 48.): put('TicketMachine', x, 9.69)
for x in (27., 33., 39., 69., 75., 81.): put('BakmilSeat', x, 9.66)
for x in (21., 42., 82.): put('Bin', x, 3.3)
put('BakmilExit', 66., 3.9, 2.85, 270); put('BakmilExit', 60., 1.2, 2.95, 90); put('BakmilExit', 78., 1.2, 2.95, 90)

# the platform
for x in (15., 27., 39., 51., 87., 93.): put('BakmilSeat', x, 2.06)
for x in (21., 45., 69., 93.): put('BakmilName', x, -.4, 2.94, 90)
for x in (12., 36., 60., 84.): put('Camera', x, 2.19, 3.2); put('Camera', x, 9.79, 3.2)
put('SosPost', 48., 1.7, 0, 0); put('Bin', 57.6, 1.75); put('Bin', 24., 1.75); put('Bin', 80., 1.75); put('TunnelClock', L, -1.2, 2.75, 270); put('TunnelClock', 0., -1.2, 2.75, 90); put('AdFruit', L, .9, .72, 270); put('AdCity', 0., .9, .72, 90)
if __name__ == '__main__':
    m = s.by_middle(); b = math.radians(m['turn'])          # the point in metro-list lies on the track
    m.update(lat=round(m['lat'] + TRACK*math.sin(b)/s.KY, 7), lon=round(m['lon'] - TRACK*math.cos(b)/s.KX, 7), note='place of x = 0, y = 0; turn: compass bearing of +x, y runs to the left of it. The point of the map lies on the track, 3.95 m beside the middle of the platform')
    s.save(HERE, 'Bakmil', 0., map=m, street=dict(z=-DOWN, stairs=[[MID - 12.96, 11.7, -DOWN], [MID + 12.96, 11.7, -DOWN]], note='the street before the house lies at z; stairs: feet of the two outer stairs. The walls of the house go down to -4'))
