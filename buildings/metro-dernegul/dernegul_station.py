"""Where every piece of Dərnəgül stands: writes station.json.   python3 metro-dernegul/dernegul_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. At x = 102 three escalators go up, at x = 0 broad stairs; the names of that end have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Modern

BAY, BAYS = 17., 6; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; well = lambda n, lanes=(): dict(piece=n, length=T[n]['length'], rise=T[n]['rise'], lanes=T[n]['lanes'] if lanes else ())
s = Modern('Dərnəgül', 'green', 102., 'Dernegul'); s.tracks('DernegulWall', 17., 'DernegulMouth'); s.edges('DernegulEdge')
for i in range(BAYS): s.put('DernegulBay', i*BAY); s.put('DernegulBench', (i + .5)*BAY, 0)
s.two([well('DernegulUp', 1), well('DernegulStairs')], 'DernegulHall', runs=('down', 'up', 'up'))
s.walls([({1: 'DernegulName', -1: 'DernegulName2'}, x) for x in (17., 51., 85.)], (34., 68.), 2.10, .84); s.goods((), 3.60, 2.75)
s.put('SosPost', 34., 0, 0, 90); s.put('SosPost', 68., 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Dernegul', s.wells[0]['rise'], map=s.by_middle())
