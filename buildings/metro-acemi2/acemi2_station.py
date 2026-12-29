"""Where every piece of Memar Əcəmi-2 stands: writes station.json.   python3 metro-acemi2/acemi2_station.py
x along the platform (0 to 144), y = 0 its middle, z = 0 its floor. From the platform two ways go up to the middle floor (5.9 m), from its ends two long flights to the halls. The names of the end at x = 0 have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Modern

L = 144.; s = Modern('Memar Əcəmi-2', 'purple', L, 'Acemi2'); s.T = T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; s.tracks('Acemi2Wall', 6., 'Acemi2Mouth'); s.edges('Acemi2Edge')
s.put('Acemi2Middle', 60.); W, M = T['Acemi2Lower']['length'], T['Acemi2First']['rise']; R = T['Acemi2Lower']['rise']; LAND = T['Acemi2Landing']['length']; F = T['Acemi2First']['length']
for k in (0, 1):
    for x in (-60., -36., -24., -12.): s.end(k, 'Acemi2Plain', x)
    s.end(k, 'Acemi2Way', -48.); s.end(k, 'Acemi2End', 0.); q = ' 2' if k else ''; s.WELL, s.RISE = 2*W + LAND, M + 2*R
    s.street(k, 'Acemi2Hall'); s.climb(k, 'Acemi2Upper', W + LAND, M + R, T['Acemi2Upper']['lanes'], ('down', 'up', 'up')); s.climb(k, 'Acemi2Lower', 0., M, T['Acemi2Lower']['lanes'], ('down', 'up', 'up'), name=1 + 2*k); s.end(k, 'Acemi2Landing', W, 0, M + R); s.climb(k, 'Acemi2First', -36. - F, 0., T['Acemi2First']['lanes'], ('down', 'up'), name=2 + 2*k)
    x = -36. - F - .4; s.door('platform' + q, 'from the way up to the platform', L + x if k == 0 else -x, 0, 0, 180*(1 - k), 5.6, 2.5, square=True)
    s.gates(k, own=True); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.7, 90); s.end(k, 'AdCity' if k else 'AdFruit', s.WELL + 3.2, -8.49, s.RISE + .72, 180)
    for x in (-20., -4.): s.end(k, 'Acemi2Seat', x, 0, 0, 90)
    s.end(k, 'Bin', -14., 0.); s.end(k, 'Bin', -10., 8.7, M); s.end(k, 'SosPost', -26., 0., 0, 270)
s.walls([({1: 'Acemi2Name', -1: 'Acemi2Name2'}, x) for x in (18., 54., 90., 126.)] + [('Acemi2Vent', x) for x in (9., 27., 45., 63., 81., 99., 117., 135.)], (36., 72., 108.), 2.10, .78)
for e in s.L:
    if e['name'] == 'Acemi2Vent': e['z'] = 1.75
for k in (1, -1):
    for x, t in ((0., 90), (L, 270)): s.put('TunnelClock', x, k*s.TRACK, 3.55, t); s.put('Camera', x, k*4.2, 3.4, t)
for x in (30., 114.): s.put('Acemi2Screen', x, 0, 3.0, 90)
if __name__ == '__main__': s.save(HERE, 'Acemi2', s.RISE, map=s.by_middle())
