"""Where every piece of Avtovağzal stands: writes station.json.   python3 metro-avtovagzal/avtovagzal_station.py
x along the platform (0 to 144), y = 0 its middle, z = 0 its floor. At both ends three escalators go up to a hall. The names of the end at x = 0 have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Modern

BAY, BAYS, L = 12., 12, 144.; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; well = dict(piece='AvtoUp', length=T['AvtoUp']['length'], rise=T['AvtoUp']['rise'], lanes=T['AvtoUp']['lanes'])
s = Modern('Avtovağzal', 'purple', L, 'Avto'); s.tracks('AvtoWall', 12., 'AvtoMouth'); s.edges('AvtoEdge')
for i in range(BAYS): s.put('AvtoBay2' if i % 2 else 'AvtoBay', i*BAY)
s.two([well, well], 'AvtoHall', runs=('down', 'up', 'up'))
s.walls([({1: 'AvtoName', -1: 'AvtoName2'}, x) for x in (29.1, 65.1, 101.1)], (47.1, 83.1, 119.1), 1.72, .80); s.goods((), 3.55, 2.75)
for x in (24., 48., 96., 120.): s.put('AvtoStand', x, 0)
for x in (36., 60., 84., 108.): s.put('AvtoSeat', x, 0, 0, 90)
s.put('SosPost', 72., 0, 0, 90)
for k in (0, 1): s.at(k); s.end(k, 'AvtoEnd', 0.); s.end(k, 'AvtoOut2' if k else 'AvtoOut', -1.1, 0, 3.25, 90); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 1.7, -8.49, s.RISE + .72, 180)
if __name__ == '__main__': s.save(HERE, 'Avto', well['rise'], map=s.by_middle())
