"""Where every piece of Nəsimi stands: writes station.json.   python3 metro-nesimi/nesimi_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. At x = 102 two escalators and stairs go up, at x = 0 broad stairs; the names of that end have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Modern

BAY, COLS, END = 6., 16, 3.; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; well = lambda n, lanes=(): dict(piece=n, length=T[n]['length'], rise=T[n]['rise'], lanes=T[n]['lanes'] if lanes else ())
s = Modern('Nəsimi', 'green', 102., 'Nesimi', 7.5); s.tracks('NesimiWall', 6., 'NesimiMouth'); s.edges('NesimiEdge'); s.bays(BAY, COLS, END); s.two([well('NesimiUp', 1), well('NesimiStairs')], 'NesimiHall')
for e in s.L:
    if e['name'] == 'NesimiEnd' and e['turn'] == 180: e['name'] = 'NesimiEnd2'
s.walls([({1: 'NesimiName', -1: 'NesimiName2'}, x) for x in (15., 39., 63., 87.)], (9., 27., 51., 75., 93.), 2.30, .95); s.goods([END + i*BAY + .62 for i in (3, 8, 13)], 3.40, 2.75, 3.0)
for i in range(1, COLS, 2): [s.put('NesimiSeat', END + i*BAY + .62 + e*.55, y, 0, 90*e) for y, e in ((3.6, 1), (-3.6, -1))]
s.put('SosPost', 3.2, 0, 0, 90); s.put('SosPost', 98.8, 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Nesimi', s.wells[0]['rise'], map=s.by_middle())
