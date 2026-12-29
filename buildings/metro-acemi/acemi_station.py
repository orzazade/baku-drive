"""Where every piece of Memar Əcəmi stands: writes station.json.   python3 metro-acemi/acemi_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. Two escalators and stairs go up at both ends; the names of the end at x = 0 have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Columns

BAY, COLS, END = 6., 16, 3.; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; up = dict(piece='AcemiUp', length=T['AcemiUp']['length'], rise=T['AcemiUp']['rise'], lanes=T['AcemiUp']['lanes'])
s = Columns('Memar Əcəmi', 'green', 102., 'Acemi'); s.tracks('AcemiWall', 6., 'AcemiMouth'); s.edges('AcemiEdge'); s.bays(BAY, COLS, END); s.two([up, up], 'AcemiHall')
s.walls([({1: 'AcemiName', -1: 'AcemiName2'}, x) for x in (21., 45., 69., 93.)], (12., 33., 57., 81.), 1.90, .75); s.goods([END + i*BAY + .4 for i in (3, 8, 13)], 3.30, 2.75, 3.0)
for i in range(COLS): s.put('AcemiStar', END + i*BAY + 4.4, 0, 4.38); s.put('AcemiLamp', END + i*BAY + 4.4, 0, 4.80)
for i in range(1, COLS, 3): [s.put('AcemiSeat', END + i*BAY + 1.4 + e*.36, y, 0, 90*e) for y, e in ((2.75, 1), (-2.75, -1))]
s.put('SosPost', 4.2, 0, 0, 90); s.put('SosPost', 97.8, 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Acemi', s.wells[0]['rise'], map=s.by_middle())
