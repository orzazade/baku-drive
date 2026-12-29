"""Where every piece of İnşaatçılar stands: writes station.json.   python3 metro-insaat/insaat_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. Stairs and two escalators go up at both ends; the names of the end at x = 0 have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Columns

BAY, COLS, END = 6., 16, 3.; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; up = dict(piece='InsaatUp', length=T['InsaatUp']['length'], rise=T['InsaatUp']['rise'], lanes=T['InsaatUp']['lanes'])
s = Columns('İnşaatçılar', 'green', 102., 'Insaat'); s.tracks('InsaatWall', 6., 'InsaatMouth'); s.edges('InsaatEdge'); s.bays(BAY, COLS, END); s.two([up, up], 'InsaatHall')
for e in s.L:
    if e['name'] == 'InsaatEnd' and e['turn'] == 180: e['name'] = 'InsaatEnd2'
s.walls([({1: 'InsaatName', -1: 'InsaatName2'}, x) for x in (15., 39., 63., 87.)], (9., 27., 51., 75., 93.), 1.90, .85); s.goods([END + i*BAY + .45 for i in (3, 8, 13)], 3.30, 2.75, 2.90)
for i in range(COLS): s.put('InsaatBall', END + i*BAY + 3.45, 0, 4.88)
for i in range(1, COLS, 2): [s.put('InsaatSeat', END + i*BAY + .45 + e*.34, y, 0, 90*e) for y, e in ((2.35, 1), (-2.35, -1))]
s.put('SosPost', 3.2, 0, 0, 90); s.put('SosPost', 98.6, 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Insaat', s.wells[0]['rise'], map=s.by_middle())
