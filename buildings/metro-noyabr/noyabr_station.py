"""Where every piece of 8 Noyabr stands: writes station.json.   python3 metro-noyabr/noyabr_station.py
x along the platform (0 to 144), y = 0 its middle, z = 0 its floor. From the platform one way at each end goes up to an upper floor (5.75 m), from there three escalators to the hall. The names of the end at x = 0 have a 2."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Modern

L = 144.; s = Modern('8 Noyabr', 'purple', L, 'Noyabr'); s.T = T = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; s.tracks('NoyabrWall', 6., 'NoyabrMouth'); s.edges('NoyabrEdge')
UP, START, AT0 = T['NoyabrFirst']['rise'], 7.30, 6.4; W, F = T['NoyabrSecond']['length'], T['NoyabrFirst']['length']; s.WELL, s.RISE = START + W, UP + T['NoyabrSecond']['rise']
for k in (0, 1):
    q = ' 2' if k else ''; [s.end(k, n, x) for n, x in (('NoyabrBay', -72.), ('NoyabrBay2', -60.), ('NoyabrBay', -48.), ('NoyabrWay', -36.), ('NoyabrEnd', 0.), ('NoyabrOver', 0.))]
    s.street(k, 'NoyabrHall'); s.climb(k, 'NoyabrSecond', START, UP, T['NoyabrSecond']['lanes'], ('down', 'up', 'up')); s.climb(k, 'NoyabrFirst', -36. + AT0, 0., T['NoyabrFirst']['lanes'], ('down', 'up'), name=1 + k)
    x = -36. + AT0 - .4; s.door('platform' + q, 'from the way up to the platform', L + x if k == 0 else -x, 0, 0, 180*(1 - k), 5.6, 2.5, square=True)
    s.gates(k, own=True, sign=2.40); s.end(k, 'Camera', s.WELL + .02, 3.6, s.RISE + 2.9, 90)
    for x in (-48., -4.): s.end(k, 'NoyabrSeat', x, 0, 0, 90)
    s.end(k, 'Bin', -44., 0.); s.end(k, 'Bin', 3., 8.0, UP); s.end(k, 'SosPost', -54., 0., 0, 270); s.end(k, 'NoyabrScreen', -42., 0, CEIL := 3.75, 90)
s.walls([('NoyabrField', x) for x in (36., 108.)], (), 0.); s.walls([('NoyabrName', x) for x in (36., 108.)], (), 2.62, off=.032)
s.walls([], (12., 60., 84., 132.), low=1.0)
for k in (1, -1):
    for x, t in ((0., 90), (L, 270)): s.put('TunnelClock', x, k*s.TRACK, 3.4, t); s.put('Camera', x, k*4.2, 3.2, t)
if __name__ == '__main__': s.save(HERE, 'Noyabr', s.RISE, map=s.by_middle())
