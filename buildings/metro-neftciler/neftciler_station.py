"""Where every piece of Neftçilər stands: writes station.json.   python3 metro-neftciler/neftciler_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. At both ends broad stairs go up to a hall. The names of the end at x = 0 have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Columns

BAY, COLS, END = 6., 16, 3.; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; up = dict(piece='NeftStairs', length=T['NeftStairs']['length'], rise=T['NeftStairs']['rise'], lanes=())
s = Columns('Neftçilər', 'red', 102., 'Neft'); s.tracks('NeftWall', 6., 'NeftMouth'); s.edges('NeftEdge'); s.bays(BAY, COLS, END); s.two([up, up], 'NeftHall')
s.walls([({1: 'NeftName', -1: 'NeftName2'}, x) for x in (15., 51., 87.)], (22.5, 57.5, 79.5), 2.05, .85); s.goods([END + i*BAY for i in (3, 8, 13)], 3.30, 2.75, 3.0)
for k in (1, -1):
    for n, x, z in (('NeftShield', 30., .62), ('NeftRound', 42., .85), ('NeftLong', 68., 1.10)): s.put(n, x if k > 0 else 102. - x, k*(s.WALL - .001), z, 0 if k > 0 else 180)
for i in range(1, COLS, 3): [s.put('NeftSeat', END + i*BAY + 3. + e*.44, y, 0, 90*e) for y, e in ((2.35, 1), (-2.35, -1))]
s.put('SosPost', 3.2, 0, 0, 90); s.put('SosPost', 98.6, 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Neft', s.wells[0]['rise'], map=s.by_middle())
