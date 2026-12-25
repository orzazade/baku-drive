"""The measured sizes of the stadium, solved from photographs (README.md, "Shape"). Metres; x to the right of the main gate, y to the back, z up; zero is the square before the gate.

The bowl is a C, open to the back. Its lines are given by `l`, metres along the outer wall from the axis of the gate, positive to the right (x > 0). `Line` is any line that follows the
wall: `at(l)` its point and the direction outwards. `warp(line)` lets the flat parts of mason.py lie on it."""
import numpy as np

FIELD = -10.3                       # track and pitch lie this much below the square
MID = 23.05                         # the middle of the pitch (y)
BLOCKS = 14                         # blocks of seats on each side of the axis
HALL = 24.25, -108.6, -83.9         # gate house: half its width, front, back
GALLERY = 109.                      # the high wall with its gallery ends here
TOWER = 59.3, 94.6                  # middle of the right tower; the left one mirrored
STAND = 47.7, 78.8, 97.3            # main stand: half its width, front, back


def oval(a, b, cy, n, size=6001, back=None):
    """back: (b, n) of the half towards the main stand, where it differs."""
    t = np.linspace(-np.pi/2, np.pi/2 + 1.2, size); c, s = np.cos(t), np.sin(t); b_, n_ = back or (b, n); b, n = np.where(s > 0, b_, b), np.where(s > 0, n_, n); r = (np.abs(c/a)**n + np.abs(s/b)**n)**(-1/n); return np.stack([r*c, cy + r*s], 1)


class Line:
    """The right half of a closed oval, measured from the axis; the left half is its mirror. end: how much of it belongs to the bowl."""
    def __init__(s, a, b, cy, n, end, back=None):
        s.P = oval(a, b, cy, n, back=back); s.L = np.r_[0, np.cumsum(np.hypot(*np.diff(s.P, axis=0).T))]; s.end = np.interp(1, [0, 1], [0, end(s.P, s.L)]) if callable(end) else end; T = np.gradient(s.P, s.L, axis=0); T /= np.hypot(*T.T)[:, None]; s.N = np.stack([T[:, 1], -T[:, 0]], 1)
    def at(s, q):
        """q: signed metres along this line. -> points (n, 2), directions outwards (n, 2)"""
        q = np.asarray(q, float); k = np.abs(q); g = np.where(q < 0, -1., 1.); p = np.stack([np.interp(k, s.L, s.P[:, i]) for i in (0, 1)], -1); n = np.stack([np.interp(k, s.L, s.N[:, i]) for i in (0, 1)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); p[..., 0] *= g; n[..., 0] *= g; return p, n


def until(y, x=0.): return lambda P, L: L[np.argmax((P[:, 1] > y) & (P[:, 0] < P[:, 0].max() - 1e-6) & (P[:, 1] > 20))]
WALL = Line(125., 94.8, 10.5, 2.1, until(91.5))                # the outer wall
END = WALL.end                                                    # about 288 m
TOP = Line(117., 86.8, 10.5, 2.1, until(86.5))                 # where the seats end
FOOT = Line(92., 60.5, 20., 2.2, until(73.), (62., 2.9))                  # the low wall round the track
LIP = Line(93.4, 53.1, 21.3, 2.26, until(64.2))                # the inner edge of the roof


def on(line, l):
    """The spot on another line that belongs to l metres along the wall (all lines are shared out alike)."""
    return line.at(np.asarray(l, float)/END*line.end)


def smooth(x, X, Y):
    x = np.abs(np.asarray(x, float)); X, Y = np.asarray(X, float), np.asarray(Y, float); h = np.diff(X); s = np.diff(Y)/h; g = np.r_[0, np.where(s[:-1]*s[1:] > 0, 2*s[:-1]*s[1:]/np.where(s[:-1] + s[1:] == 0, 1, s[:-1] + s[1:]), 0), s[-1]]; i = np.clip(np.searchsorted(X, x, 'right') - 1, 0, len(h) - 1); f = np.clip((x - X[i])/h[i], 0, 1)
    return (2*f**3 - 3*f**2 + 1)*Y[i] + (f**3 - 2*f**2 + f)*h[i]*g[i] + (3*f**2 - 2*f**3)*Y[i + 1] + (f**3 - f**2)*h[i]*g[i + 1]


def top(l): return smooth(l, [0, 138, 168, 192, 206, 226, 246, 266, 288], [3.55, 3.55, 2.9, 1.5, .8, -.35, -1.3, -2.5, -3.5])          # upper end of the seats
def land(l): return smooth(l, [0, 118, 172, 206, 226, 246, 266, 288], [0, 0, -.8, -2.7, -3.9, -4.9, -6.1, -7.1])                       # the road outside the wall
def crown(l): return land(l) + 3.75 + .25*smooth(l, [0, 200, 288], [0, 0, 1])                                                          # top of the low wall
def eaves(l): return smooth(l, [0, 75, 145, 183, 222, 244, 265, 288], [18.3, 17.9, 15.6, 13.5, 11., 9.3, 7.6, 5.9])                    # outer edge of the roof
def lip(l): return smooth(l, [0, 40, 88, 150, 215, 288], [23., 23., 22.2, 19.9, 16.6, 13.])                                            # its inner edge
def rows(l): return (top(l) - (FIELD + 1.15))/.42                                                                                      # rows of seats


def warp(line, scale=1.):
    def f(P, N):
        p, n = line.at(P[:, 0]*scale); t = np.stack([-n[:, 1], n[:, 0]], 1); return np.concatenate([p + n*P[:, 1:2], P[:, 2:]], 1), np.concatenate([t*N[:, :1] + n*N[:, 1:2], N[:, 2:]], 1)
    return f


SOUTH = -7.2                        # the yard behind the main stand


def ground():
    """The land round the stadium, for pictures and for the check: (corners, triangles)."""
    l = np.linspace(-END, END, 241); p, n = WALL.at(l); z = land(l); V, F = [], []; out = [-.9, 3., 9., 20., 60., 400.]
    for o in out: V.append(np.column_stack([p + n*o, z]))
    k = len(l)
    for r in range(len(out) - 1):
        i = np.arange(k - 1) + r*k; F += [np.stack([i, i + k, i + k + 1], 1), np.stack([i, i + k + 1, i + 1], 1)]
    V = np.concatenate(V); b = len(V); far = [p[0] + n[0]*o for o in out], [p[-1] + n[-1]*o for o in out]; S = np.array([[*far[0][i], SOUTH] for i in range(len(out))] + [[*far[1][i], SOUTH] for i in range(len(out))] + [[-52., 97.6, SOUTH], [52., 97.6, SOUTH], [0, 600., SOUTH]]); V = np.concatenate([V, S]); m = len(out); a, c, d, e = b, b + m, b + 2*m, b + 2*m + 2
    G = [[a + i, d, a + i + 1] for i in range(m - 1)] + [[c + i, c + i + 1, d + 1] for i in range(m - 1)] + [[a + m - 1, d, e], [d, d + 1, e], [d + 1, c + m - 1, e]]; F = np.concatenate(F + [np.array(G)]); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2]; F = np.where(g[:, None] < 0, F[:, ::-1], F); return V, F
