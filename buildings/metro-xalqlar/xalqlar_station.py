"""Where every piece of Xalqlar Dostluğu stands: writes station.json.   python3 metro-xalqlar/xalqlar_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. At x = 102 two escalators and stairs go up to a hall, at x = 0 broad stairs. The names of the end at x = 0 have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Columns

BAY, COLS, END = 6., 16, 3.; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; up, stairs = (dict(piece=n, length=T[n]['length'], rise=T[n]['rise'], lanes=T[n]['lanes'] if n == 'XalqUp' else ()) for n in ('XalqUp', 'XalqStairs'))
s = Columns('Xalqlar Dostluğu', 'red', 102., 'Xalq'); s.tracks('XalqWall', 6., 'XalqMouth'); s.edges('XalqEdge'); s.bays(BAY, COLS, END); s.two([up, stairs], 'XalqHall')
s.walls([({1: 'XalqName', -1: 'XalqName2'}, x) for x in (15., 39., 63., 87.)], (45., 57., 99.), 2.30, .85); s.goods([END + i*BAY for i in (3, 8, 13)], 3.30, 2.75, 3.0)
for i in range(0, COLS, 2): s.put('XalqRing', END + (i + 1)*BAY, 0, 3.98)
for k in (1, -1):
    for n, x in (('XalqLeaves', 8.5), ('XalqTree', 22.), ('XalqLeaves', 32.), ('XalqLeaves', 70.), ('XalqTree', 80.), ('XalqLeaves', 94.5)): s.put(n, x if k > 0 else 102. - x, k*(s.WALL - .001), .48, 0 if k > 0 else 180)
for i in range(1, COLS, 3): [s.put('XalqSeat', END + i*BAY + 3. + e*.38, y, 0, 90*e) for y, e in ((2.35, 1), (-2.35, -1))]
s.put('SosPost', 3.2, 0, 0, 90); s.put('SosPost', 98.6, 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Xalq', s.wells[0]['rise'], map=s.by_middle())
