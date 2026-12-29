"""Where every piece of Həzi Aslanov stands: writes station.json.   python3 metro-aslanov/aslanov_station.py
x along the platform (0 to 114), y = 0 its middle, z = 0 its floor. At x = 114 three escalators go up to a hall, at x = 0 two and stairs. The names of the end at x = 0 have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Columns

BAY, COLS, END, L = 6., 18, 3., 114.; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; well = lambda n: dict(piece=n, length=T[n]['length'], rise=T[n]['rise'], lanes=T[n]['lanes'])
s = Columns('Həzi Aslanov', 'red', L, 'Aslan'); s.tracks('AslanWall', 6., 'AslanMouth'); s.edges('AslanEdge'); s.bays(BAY, COLS, END); s.two([well('AslanThree'), well('AslanTwo')], 'AslanHall', runs=('down', 'up', 'up'))
for e in s.L:          # every third bay has no net over it
    if e['name'] == 'AslanBay' and round((e['x'] - END)/BAY) % 3 == 2: e['name'] = 'AslanPlain'
s.walls([('AslanName', x) for x in (15., 57., 99.)], (27., 39., 75., 87.), 2.05, .80); s.goods([END + i*BAY + 3.55 for i in (5, 11)], 2.90, 2.75, 2.90)
for i in range(1, COLS, 3): [s.put('AslanSeat', END + i*BAY + 3. + e*.50, y, 0, 90*e) for y, e in ((2.35, 1), (-2.35, -1))]
s.put('SosPost', 33., 0, 0, 90); s.put('SosPost', 81., 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Aslan', s.wells[0]['rise'], map=s.by_middle())
