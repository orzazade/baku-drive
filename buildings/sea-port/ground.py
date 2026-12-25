"""What lies round the house and belongs to it: the plaza under the band with its two flights of steps, two lawns with anchors, the terrace over the quay."""
import numpy as np
import cladding as cl
from curtain import lay
import shape as S
from skin import Face, poly, slab, run, post, marks, PANEL, GRANITE, BAR, BLACK, dice
from house import drum, LOW

STEPS = [(S.STEP - .32*k, S.FLOOR - .162*(k + 1)) for k in range(8)]; MID = S.STEP - .32*8; LOWER = [(MID - 1.25 - .32*k, .9 - .15*(k + 1)) for k in range(6)]          # front edge and height of each step
BEDS = [(-17.5, -12.6), (12.6, 17.5)]


def box(x0, x1, y0, y1, z, tone=1., mat='Granite', low=LOW): slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], low, z, np.asarray(GRANITE)*tone, mat)


def tread(x0, x1, y0, y1, z, tone=1.):
    """A step: a dark front of granite, a pale worn top."""
    q = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); slab(q, LOW, z, GRANITE*.62, 'Granite', caps=(True, False)); poly(np.column_stack([q, np.full(4, z)]), 'Pave', np.array([.56, .54, .50])*tone, q/2.4, (0, 0, 1))


def plaza():
    """Polished slabs with dark bands from pillar to pillar."""
    X = [-40.2, -26.6, *[k for x in S.PILLARS for k in (x - .6, x + .6)], 26.6, 40.2]; Y = [S.STEP, -15.2, -14., -9.2, -8., S.HALL + .05]; z = S.FLOOR
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            a, b, c, d = X[i], X[i + 1], Y[j], Y[j + 1]
            if (i in (0, len(X) - 2)) and j > 0: continue
            if i in (0, len(X) - 2): d = S.WF + .05
            band = (i % 2 == 0 and 0 < i < len(X) - 2) or j in (1, 3); t = (.52, .505, .475) if band else (.98, .955, .90)
            q = np.array([(a, c), (b, c), (b, d), (a, d)]); poly(np.column_stack([q, np.full(4, z)]), 'Pave', t, q/2.4, (0, 0, 1))
    x = 40.2; poly([(-x, S.STEP, LOW), (x, S.STEP, LOW), (x, S.STEP, z), (-x, S.STEP, z)], 'Granite', GRANITE, np.array([(0, 0), (33, 0), (33, 2.2), (0, 2.2)]), (0, -1, 0))


def steps():
    G = [-35.2, *[k for b in BEDS for k in b], 35.2]; H = [-39.6, *[k for b in BEDS for k in (b[0] - .45, b[1] + .45)], 39.6]
    for (y, z), n in zip(STEPS, range(8)):
        for a, b in zip(G[::2], G[1::2]): tread(a + .003*(n % 2), b - .003*(n % 2), y - .32, y + .02, z)
    for a, b in zip(H[::2], H[1::2]): tread(a + .003, b - .003, MID - 1.25, MID + .02, .9, 1.1)
    for (y, z), n in zip(LOWER, range(6)):
        for a, b in zip(H[::2], H[1::2]): tread(a + .003*(n % 2), b - .003*(n % 2), y - .32, y + .02, z if n < 5 else .02)
    # cheeks at both ends, with a short flight to the side doors behind them
    for s in (-1, 1):
        a, b = sorted((s*35.2, s*35.75)); box(a, b, MID - .35, S.STEP + .1, 3.0, 1.05); a, b = sorted((s*35.74, s*40.19)); box(a, b, S.STEP - 1.9, S.STEP + .02, S.FLOOR - .01, 1.02); a, b = sorted((s*35.76, s*40.215)); box(a, b, S.STEP - 2.25, S.STEP - 1.88, 3.0, 1.05); a, b = sorted((s*39.85, s*40.23)); box(a, b, S.STEP - 1.9, S.STEP + 1.8, 2.997, 1.05)
        a, b = sorted((s*36.2, s*39.4)); box(a, b, MID - .55, S.STEP - 2.24, .9 + .75, 1.04)


def beds():
    for k, (a, b) in enumerate(BEDS):
        P = [(S.STEP + .05, S.FLOOR + .12, 0.), (S.STEP - .5, S.FLOOR + .10, 0.), (MID - .15, 1.12, .25), (MID - 1.2, 1.05, .45), (LOWER[-1][0] - .35, .32, .75)]; w = .34          # y, height of the kerb, how much wider
        for (y0, z0, e0), (y1, z1, e1) in zip(P[:-1], P[1:]):
            for s, x in ((-1, a), (1, b)):
                o0, o1, i0, i1 = x + s*e0, x + s*e1, x + s*(e0 - w), x + s*(e1 - w); T = [(o0, y0, z0), (o1, y1, z1), (i1, y1, z1), (i0, y0, z0)]; poly(T, 'Pave', (.62, .60, .55), np.array([(0, 0), (.6, 0), (.6, .15), (0, .15)]), (0, 0, 1))
                for q0, q1, m in ((o0, o1, s), (i0, i1, -s)): poly([(q0, y0, LOW), (q1, y1, LOW), (q1, y1, z1), (q0, y0, z0)], 'Granite', GRANITE*1.1, np.array([(y0, LOW), (y1, LOW), (y1, z1), (y0, z0)])/2.4, (m, 0, 0))
            n = 5; X0, X1 = np.linspace(a - e0 + w, b + e0 - w, n), np.linspace(a - e1 + w, b + e1 - w, n)
            for i in range(n - 1): q = np.array([(X0[i], y0, z0 - .10), (X1[i], y1, z1 - .10), (X1[i + 1], y1, z1 - .10), (X0[i + 1], y0, z0 - .10)]); [poly(q[list(t)], 'Lawn', (1., 1., 1.), q[list(t), :2]/3., (0, 0, 1)) for t in ((0, 1, 2), (0, 2, 3))]
        y, z, e = P[-1]; q = [(a - e, y - w), (b + e, y - w), (b + e, y), (a - e, y)]; slab(q, LOW, z, GRANITE*1.12, 'Granite'); q = [(a, S.STEP + .05), (b, S.STEP + .05), (b, S.STEP + .3), (a, S.STEP + .3)]; slab(q, S.FLOOR - .2, S.FLOOR + .12, GRANITE*1.12, 'Granite'); anchor((a + b)/2 + .2, MID - .2, 1.05, 1 if k else -1)


def anchor(x, y, z, s):
    """An old ship's anchor that leans against a stone."""
    c = np.array([x, y, z]); T = np.array([.022, .024, .028]); up = np.array([.12*s, .55, .83]); up = up/np.linalg.norm(up); side = np.array([1., 0, 0]); side = side - up*(side@up); side /= np.linalg.norm(side); foot = c + [0, 0, .15]; head = foot + up*2.7
    cl.beam(foot - up*.1, head, .20, .16, T, 'Frame', up=(1, 0, 0)); cl.beam(foot - side*.95, foot + side*.95, .32, .34, T, 'Frame', up=up)
    for k in (-1, 1): a = foot + side*k*.85; b = a + side*k*.18 + up*1.35; cl.beam(a, b, .22, .16, T, 'Frame', up=side); cl.beam(b - up*.45 - side*k*.02, b + up*.12 + side*k*.05, .34, .10, T, 'Frame', up=side)
    m = np.cross(up, side); R = .17; A = np.linspace(0, 2*np.pi, 11); [cl.beam(head + up*(R + .08) + (up*np.cos(p) + m*np.sin(p))*R, head + up*(R + .08) + (up*np.cos(q) + m*np.sin(q))*R, .07 + .004*(i % 2), .07 + .004*(i % 2), T, 'Frame', up=side) for i, (p, q) in enumerate(zip(A[:-1], A[1:]))]
    cl.box(x - .2 + .5*s, x + .5 + .5*s, y - .1, y + .55, z - .5, z + .45, (1., 1., .97), 'Granite', .06)


def terrace():
    """The terrace to the sea on its granite wall, with one wide flight of steps down to the quay."""
    X, a, b, z = 43.2, S.WB - .3, S.TERRACE, S.FLOOR; lo, hi = -8.2, .9          # the opening for the steps
    q = np.array([(-X, a), (X, a), (X, b), (-X, b)]); poly(np.column_stack([q, np.full(4, z)]), 'Pave', (.62, .60, .565), q/2.4, (0, 0, 1))
    for f in (Face((X, a), (X, b)), Face((X, b), (-X, b)), Face((-X, b), (-X, a))): p = np.array([(0, LOW), (f.long, LOW), (f.long, z), (0, z)]); poly([f.p(*k) for k in p], 'Granite', GRANITE, p/2.4, f.out)
    for x0, x1 in ((-X - .006, lo), (hi, X + .006)): slab([(x0, b - .32), (x1, b - .32), (x1, b + .06), (x0, b + .06)], z - .15, z + .62, GRANITE*1.08, 'Granite')
    for s in (-1, 1): x0, x1 = sorted((s*(X + .012), s*(X - .32))); slab([(x0, a + .3), (x1, a + .3), (x1, b - .33), (x0, b - .33)], z - .15, z + .62, GRANITE*1.08, 'Granite')
    for s in (-1, 1): poly([(s*(S.WX - .2), a, LOW), (s*X, a, LOW), (s*X, a, z), (s*(S.WX - .2), a, z)], 'Granite', GRANITE, np.array([(0, 0), (1.2, 0), (1.2, 2.2), (0, 2.2)]), (0, -1, 0))
    n = 13
    for k in range(n): tread(lo + .35 + .003*(k % 2), hi - .35 - .003*(k % 2), b + .33*k - .02, b + .33*(k + 1), z - z/n*(k + 1) + (.02 if k == n - 1 else 0.))
    for x in (lo, hi - .35):
        c = [(b, z + .62), (b + .33*n - .3, .72), (b + .33*n - .3, LOW), (b, LOW)]
        for xx, o in ((x, -1), (x + .35, 1)): poly([(xx, y, h) for y, h in c], 'Granite', GRANITE, np.array(c)/2.4, (o, 0, 0))
        poly([(x, *c[0]), (x + .35, *c[0]), (x + .35, *c[1]), (x, *c[1])], 'Granite', GRANITE*1.1, np.array([(0, 0), (.15, 0), (.15, 1.8), (0, 1.8)]), (0, .4, 1)); poly([(x, c[1][0], LOW), (x + .35, c[1][0], LOW), (x + .35, c[1][0], .72), (x, c[1][0], .72)], 'Granite', GRANITE, np.array([(0, 0), (.15, 0), (.15, 1.6), (0, 1.6)]), (0, 1, 0))


def build(): plaza(); steps(); beds(); terrace()
