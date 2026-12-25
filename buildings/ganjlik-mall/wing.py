"""The white wing along the avenue and round both corners, its tall columns and the open beams behind it."""
import numpy as np
import cladding as cl
import shape as S
from skin import plates, poly, WHITE, BLACK, dice
from porch import drum

XI, YI = 95.2, -62.9          # inner edge of the wing: right and left (mirrored a hand further in), and along the avenue
_x = np.linspace(-101., 101., 405); _k = np.exp(-(np.arange(-24, 25)*.5/4.5)**2); _k /= _k.sum(); _h = [np.convolve(np.pad(f(_x), 24, 'edge'), _k, 'valid') for f in (S.head, S.rear)]


def plane(x, y):
    """Height of the slanting plane of the beams, smooth along the avenue."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); f = np.clip((y - S.COL_Y)/(S.REAR_Y - S.COL_Y), 0., 1.25); return np.interp(x, _x, _h[0])*(1 - f) + np.interp(x, _x, _h[1])*f


def out(x, y): return np.maximum.reduce([(np.asarray(x) - XI)/(S.WING_R - XI), (-np.asarray(x) - XI)/(-S.WING_L - XI), (YI - np.asarray(y))/(YI - S.WING_OUT), np.zeros(np.broadcast(x, y).shape)])
def low(x, y): return plane(np.clip(x, -94.4, 94.6), np.maximum(y, S.COL_Y)) + .05 + 1.0*out(x, y)
def high(x, y): return plane(np.clip(x, -94.4, 94.6), np.maximum(y, S.COL_Y)) + 1.0 + .38*out(x, y)


def wing():
    end = {1: -37.8, -1: -39.6}; cells = []; X = np.linspace(-XI, XI, 132)
    for a, b in zip(X[:-1], X[1:]):
        for t0, t1 in ((0, .16), (.16, 1.)): y0, y1 = YI + (S.WING_OUT - YI)*t0, YI + (S.WING_OUT - YI)*t1; cells.append([(a, y0), (b, y0), (b, y1), (a, y1)])
    for s, xo in ((1, S.WING_R), (-1, S.WING_L)):
        xi = XI*s; Y = np.linspace(end[s], YI, 18)
        for a, b in zip(Y[:-1], Y[1:]):
            for t0, t1 in ((0, .16), (.16, 1.)): x0, x1 = xi + (xo - xi)*t0, xi + (xo - xi)*t1; cells.append([(x0, a), (x0, b), (x1, b), (x1, a)])
        c, o = (xi, YI), (xo, S.WING_OUT); cells += [[c, (xo, YI), o], [c, o, (xi, S.WING_OUT)]]
    g = lambda f, q: np.array([[x, y, float(f(x, y))] for x, y in q]); tri = lambda q: [q] if len(q) == 3 else [q]
    plates([g(low, q) for q in cells], WHITE*.98, [(0, 0, -1)]*len(cells), 'White', gap=.022, thick=.045); plates([g(high, q) for q in cells], WHITE*.93, [(0, 0, 1)]*len(cells), 'White', gap=.02, thick=.045)
    line = [(XI, end[1])] + [(XI, y) for y in np.linspace(end[1], YI, 18)[1:]] + [(x, YI) for x in X[::-1][1:]] + [(-XI, y) for y in np.linspace(YI, end[-1], 18)[1:]]
    rim = [(S.WING_R, y) for y in np.linspace(end[1], YI, 18)] + [(S.WING_R, S.WING_OUT)] + [(x, S.WING_OUT) for x in X[::-1]] + [(S.WING_L, S.WING_OUT)] + [(S.WING_L, y) for y in np.linspace(YI, end[-1], 18)]
    def fascia(L, s, tone):
        for a, b in zip(L[:-1], L[1:]):
            if np.hypot(b[0] - a[0], b[1] - a[1]) < 1e-6: continue
            n = np.array([b[1] - a[1], a[0] - b[0], 0.])*s; a0, b0 = a, b; e = n[:2]/np.hypot(*n[:2])*.017; a, b = np.array(a) - e, np.array(b) - e; q = np.array([[*a, float(low(*a0)) + .003], [*b, float(low(*b0)) + .003], [*b, float(high(*b0)) - .003], [*a, float(high(*a0)) - .003]]); poly(q, 'White', tone, np.array([(0, 0), (.6, 0), (.6, .3), (0, .3)]), n)
    fascia(rim, -1, WHITE*1.03); fascia(line, 1, WHITE*.97)
    for a, b in ((line[0], rim[0]), (line[-1], rim[-1])): poly([[*a, float(low(*a))], [*b, float(low(*b))], [*b, float(high(*b))], [*a, float(high(*a))]], 'White', WHITE, look=(0, 1, 0))


def beam(a, b, wide, deep, up=.5, tone=WHITE):
    P = [np.array([*p, float(plane(*p)) + up]) for p in (a, b)]; cl.beam(P[0], P[1], wide, deep, tone, 'White')


def columns():
    for i, x in enumerate(S.COLS):
        z0 = -3.2 if i < 6 or i > 19 else S.TOP - .1 if S.BOX[0] - .3 < x < S.BOX[1] else S.BLOCK_TOP - .2 if x < S.STONE_M else S.TERRACE - .1; y = S.COL_Y if z0 < 15 or True else S.COL_Y; z1 = float(plane(x, y)) + .12; c = (x, y)
        drum(c, S.COL_R, z0, z1 - 1.0, WHITE*1.03); drum(c, (S.COL_R, .36), z1 - 1.0, z1, WHITE*1.03, caps=(False, True))
        for z in np.arange(z1 - 1., z0 + .5, -3.05): drum(c, S.COL_R + .012, z - .03, z + .03, WHITE*.62, n=28, caps=(True, True))
        if z0 < 0 and i < 6: drum(c, S.COL_R + .10, -.05, .12, (.25, .25, .25), 'Frame', caps=(False, True))
        x_ = float(np.clip(x, -94.4, 94.6)); ry = float(S.rear_y(x)); beam((x_, YI + .02), (x_, ry - .15), .44, .86, .52)
        r = float(plane(x, ry)) + .12; base = 18.4 if 2 <= i <= 19 else (S.KTOP if i < 3 else S.NTOP) - .1; drum((x, ry), .42, base, r - .7, WHITE); drum((x, ry), (.42, .27), r - .7, r, WHITE, caps=(False, True))


def beams():
    X = S.COLS
    for y, w, d, up in ((-58.3, .28, .52, .66), (-54.2, .28, .52, .66), (-50.1, .28, .52, .66), (-46., .28, .52, .66), (None, .44, .86, .52)):
        for a, b in zip(X[:-1], X[1:]):
            m = np.linspace(a, b, 2 if a - b < 9 else 3)
            for i, (p, q) in enumerate(zip(m[:-1], m[1:])): beam((p, y or float(S.rear_y(p))), (q, y or float(S.rear_y(q))), w + .004*(i % 2), d + .004*(i % 2), up)
        for x, xi in ((X[0], XI), (X[-1], -XI)): h = y or float(S.rear_y(x)); beam((x, h), (xi, h), w, d, up)


def build(): wing(); columns(); beams()
