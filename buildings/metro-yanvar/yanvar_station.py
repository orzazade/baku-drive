"""Where every piece of 20 Yanvar stands: writes station.json.   python3 metro-yanvar/yanvar_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. At x = 102 two escalators and stairs go up, at x = 0 stairs only; the names of that end have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Columns

BAY, COLS, END = 4.5, 22, 1.5; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; well = lambda n, lanes=(): dict(piece=n, length=T[n]['length'], rise=T[n]['rise'], lanes=T[n]['lanes'] if lanes else ())
s = Columns('20 Yanvar', 'green', 102., 'Yanvar'); s.tracks('YanvarWall', 6., 'YanvarMouth'); s.edges('YanvarEdge'); s.bays(BAY, COLS, END); s.two([well('YanvarUp', 1), well('YanvarStairs')], 'YanvarHall')
s.walls([({1: 'YanvarName', -1: 'YanvarName2'}, x) for x in (21., 45., 69., 93.)] + [('YanvarPlates', x) for x in (9., 33., 57., 81.)], (13., 27., 39., 63., 75.), 1.72, .62); s.goods([END + i*BAY for i in (4, 11, 18)], 3.30, 2.75, 3.0)
for e in s.L:
    if e['name'] == 'YanvarPlates': e['z'] = .28
for i in range(2, COLS, 3): [s.put('YanvarSeat', END + (i + .5)*BAY + e*.40, y, 0, 90*e) for y, e in ((2.30, 1), (-2.30, -1))]
for i in range(2, COLS, 4): s.put('YanvarField', END + (i + .5)*BAY, 0, 4.34); s.put('YanvarDisc', END + (i + 2.5)*BAY, 0, 4.34) if i + 2 < COLS else None
s.put('SosPost', 4.2, 0, 0, 90); s.put('SosPost', 97.8, 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Yanvar', s.wells[0]['rise'], map=s.by_middle())
