"""Where every piece of Azadlıq prospekti stands: writes station.json.   python3 metro-azadliq/azadliq_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. At x = 102 three escalators go up, at x = 0 broad stairs; the names of that end have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Modern

BAY, BAYS, CROWN = 17., 6, 7.40; T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; well = lambda n, lanes=(): dict(piece=n, length=T[n]['length'], rise=T[n]['rise'], lanes=T[n]['lanes'] if lanes else ())
s = Modern('Azadlıq prospekti', 'green', 102., 'Azadliq'); s.tracks('AzadliqWall', 17., 'AzadliqMouth'); s.edges('AzadliqEdge')
for i in range(BAYS): s.put('AzadliqBay', i*BAY); s.put('AzadliqLamp', (i + .5)*BAY, 0, CROWN)
s.two([well('AzadliqUp', 1), well('AzadliqStairs')], 'AzadliqHall', runs=('down', 'up', 'up'))
s.walls([({1: 'AzadliqName', -1: 'AzadliqName2'}, x) for x in (12.75, 46.75, 80.75)] + [('AzadliqStar', x) for x in (4.25, 21.25, 38.25, 55.25, 72.25, 89.25, 98.)] + [('AzadliqPier', x) for x in (17., 34., 51., 68., 85.)], (29.5, 63.5, 97.), 1.98, .80); s.goods((), 3.55, 2.75)
for e in s.L:
    if e['name'] in ('AzadliqStar', 'AzadliqPier'): e['z'] = 1.72 if e['name'] == 'AzadliqStar' else .60
for x in (17., 34., 51., 68., 85.): s.put('AzadliqPost', x + 1.6, 0)
s.put('SosPost', 25.5, 0, 0, 90); s.put('SosPost', 76.5, 0, 0, 270)
for k in (0, 1): s.at(k); s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.4, 90)
if __name__ == '__main__': s.save(HERE, 'Azadliq', s.wells[0]['rise'], map=s.by_middle())
