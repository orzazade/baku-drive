"""Where every piece of Koroğlu stands: writes station.json.   python3 metro-koroglu/koroglu_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. Stairs and a hall at both ends; the end at x = 102 has the names without a number, the one at x = 0 those with 2."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Columns

BAY, COLS, END = 6.0, 16, 3.0
s = Columns('Koroğlu', 'red', 102., 'Koroglu'); s.tracks('KorogluWall', 6., 'KorogluMouth'); s.edges('KorogluEdge'); s.bays(BAY, COLS, END); s.ends('KorogluStairs', 'KorogluHall', (17.9, 8.5, 2.6, 2.25))
s.walls([({1: 'KorogluName', -1: 'KorogluName2'}, x) for x in (21., 57., 81.)], (6., 10., 29., 33., 38., 42., 65., 69., 90., 94.), 1.78, .72); s.goods([END + i*BAY for i in (3, 8, 13)], 3.30, 2.75, 3.15)
for i in range(1, COLS, 2): [s.put('KorogluSeat', END + (i + .5)*BAY + e*.293, y, 0, 90*e) for y, e in ((1.95, 1), (-1.95, -1))]
s.put('KorogluShield', 100.6, 3.0, 0, 90); s.put('SosPost', 4.2, 0, 0, 90); s.put('SosPost', 97.8, 0, 0, 270)
for k in (0, 1): s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180); s.end(k, 'AdTea', s.WELL + 13.2, 8.49, s.RISE + 1.0, 0)
if __name__ == '__main__': s.save(HERE, 'Koroglu', s.RISE, map=s.by_middle())
