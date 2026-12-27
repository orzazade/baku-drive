"""Where things are: degrees to metres of the game and back, and the ground of the game as far as anybody has read it (metres of the game's own height).
Read by the game team: nine heights round the tower (maiden-tower/around.py) and the zero of six models. Between them a smooth sheet; a guess everywhere else."""
import numpy as np
LON, LAT, EX, NY = 49.8425, 40.37, 84931.25, 111041.76
def world(lat, lon): return (lon - LON)*EX, (lat - LAT)*NY
def degrees(x, y): return round(LAT + y/NY, 7), round(LON + x/EX, 7)
_a = np.radians(-16.7); _t = lambda x, y: (-448.9 + x*np.cos(_a) - y*np.sin(_a), -427.8 + x*np.sin(_a) + y*np.cos(_a))
READ = [(*_t(x, y), -17.7 + z) for x, y, z in ((-20, -25, .2), (0, -25, -.6), (20, -25, -1.2), (-20, -5, .9), (0, -5, 0.), (20, -5, -.4), (-20, 15, 1.5), (0, 15, .6), (20, 15, .3))]
READ += [(-438.8, -343.6, -13.8), (-582.1, -511.1, -13.7), (-526.4, -136.7, -9.1), (-665., -511.9, -3.), (-789., -421.4, 7.8)]
READ += [(-404., -509., -19.4), (-370., -430., -18.6), (-487., -575., -19.2), (-350., -330., -17.)]          # guesses: the avenue by the sea
_P = np.array(READ); _k = lambda r: r
_A = np.linalg.norm(_P[:, None, :2] - _P[None, :, :2], axis=2); _n = len(_P); _Q = np.c_[np.ones(_n), _P[:, :2]/100]; _M = np.block([[-_A - .0*np.eye(_n), _Q], [_Q.T, np.zeros((3, 3))]]); _w = np.linalg.solve(_M, np.r_[_P[:, 2], 0, 0, 0])
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.zeros(x.shape) + _w[_n] + _w[_n + 1]*x/100 + _w[_n + 2]*y/100
    for (a, b, _), w in zip(_P, _w[:_n]): r = r - w*np.hypot(x - a, y - b)
    return r
if __name__ == '__main__':
    for n, x, y in (('tower', -449, -428), ('square', -505, -455), ('bazaar', -497, -410), ('inn', -493, -484), ('avenue', -416, -510), ('middle', -560, -500), ('hajinski', -398, -412)): print(n, round(float(height(x, y)), 1))
