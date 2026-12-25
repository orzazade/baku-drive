"""The walls: two wings with their windows, the glass hall behind the court, the glass front to the sea, plinth, stairs at the side."""
import numpy as np
import cladding as cl
from curtain import lay
import shape as S
from skin import Face, panels, window, glass, marks, run, post, poly, plates, slab, reveal, PANEL, GRANITE, BAR, BROWN, BLACK, dice

LOW = -3.2; PIT = lambda i, j: int(dice.integers(0, 16)); HALL = lambda i, j: int(dice.integers(16, 28)); WIDE = [5.65, 7.05, 9.95, 11.4]


def grid(L): return marks(0., L, 1.22)


def plinth(f, z1=S.FLOOR + .35, z0=LOW, out=.03): e = out + .002; q = [(-e, z0), (f.long + e, z0), (f.long + e, z1), (-e, z1)]; P = np.array([f.p(u, z, out) for u, z in q]); poly(P, 'Granite', GRANITE, np.array(q)/2.4, f.out); poly([f.p(-e, z1, out), f.p(f.long + e, z1, out), f.p(f.long, z1, -.1), f.p(0, z1, -.1)], 'Granite', GRANITE, np.array([(0, 0), (1, 0), (1, .1), (0, .1)]), (0, 0, 1))


def front(s):
    """The front of one wing, as the left one is; the right one is its mirror."""
    a, b = (-S.WX, -26.8) if s < 0 else (26.8, S.WX); f = Face((a, S.WF), (b, S.WF)); m = (lambda x0, x1, z0, z1: (x0 + S.WX, x1 + S.WX, z0, z1)) if s < 0 else (lambda x0, x1, z0, z1: (-x1 - 26.8, -x0 - 26.8, z0, z1))
    W = [((-37.4, -35.6, 11.5, 12.95), 2, 1), ((-34.95, -33.65, 11.5, 12.95), 1, 1), ((-33.2, -28.95, 11.5, 12.95), 3, 1), ((-28.45, -27.45, 11.5, 12.95), 1, 1), ((-39.45, -35.6, 7.3, 9.75), 3, [8.6]), ((-34.95, -33.65, 7.3, 9.75), 1, [8.6]), ((-28.45, -27.5, 8.95, 9.8), 1, 1),
         ((-39.4, -35.6, 4.75, 5.5), 3, 1), ((-34.95, -33.65, 4.75, 5.5), 1, 1), ((-36.4, -35.6, 3.15, 4.5), 1, 1), ((-34.95, -33.65, S.FLOOR + .36, 4.5), 1, 1), ((-28.5, -27.5, 4.35, 5.6), 1, 1), ((-28.5, -27.5, 2.6, 3.35), 1, 1)]
    H = [m(*q) for q, _, _ in W]; panels(f, grid(f.long), S.JOINTS, H, wide=WIDE)
    for q, (_, c, r) in zip(H, W): window(f, q, c, r)
    plinth(f)


def side(s):
    """The end wall: narrow windows in three rows, a stair up to its door."""
    a, b = ((-S.WX, S.WB), (-S.WX, S.WF)) if s < 0 else ((S.WX, S.WF), (S.WX, S.WB)); f = Face(a, b); u = lambda y: f.y(y); H, K = [], []
    for z0, z1, L in ((11.55, 12.95, ((-18.9, -17.2), (-15.9, -12.4), (-11., -6.9), (-5.7, -1.6), (-.4, 3.7), (5., 8.8))), (7.1, 9.7, ((-15.9, -12.2), (-11., -6.9), (-5.7, -1.6), (-.4, 3.7), (5., 8.8))), (2.95, 5.4, ((-15.9, -12.2), (-11., -6.9), (-.4, 3.7), (5., 8.8)))):
        for y0, y1 in L: q = sorted((u(y0), u(y1))); H.append((q[0], q[1], z0, z1)); K.append(3 if y1 - y0 > 2 else 1)
    door = sorted((u(-4.9), u(-2.7))); H.append((*door, S.FLOOR + .36, 4.7)); K.append(2); panels(f, grid(f.long), [z + .003 for z in S.JOINTS], H, wide=[z + .003 for z in WIDE])
    for q, k in zip(H, K): window(f, q, k, 1 if q[3] - q[2] < 2 else [q[2] + 1.55])
    plinth(f, S.FLOOR + .356); stair(s)


def stair(s):
    """Outside stair along the end wall: up from the sea side to a landing with granite walls."""
    x = lambda d: s*(S.WX + d); box = lambda d0, d1, y0, y1, z1, t=1.: slab([(x(d0), y0), (x(d1), y0), (x(d1), y1), (x(d0), y1)], LOW, z1, GRANITE*t, 'Granite'); n = 14
    box(.02, 2.5, -7.4, -1.4, S.FLOOR - .02)
    for k in range(n): box(.02, 2.5, -1.4 + .33*k, -1.4 + .33*(k + 1) + (.0 if k < n - 1 else 0.), S.FLOOR - .02 - S.FLOOR/n*(k + 1) + .0)
    box(2.5, 2.85, -7.4, -1.4, 3.15); box(.02, 2.85, -7.75, -7.4, 3.15); c = [(-1.4, 3.15), (3.4, .85), (3.4, LOW), (-1.4, LOW)]; P = lambda d: [(x(d), y, z) for y, z in c]
    for d, o in ((2.5, -1), (2.85, 1)): poly(P(d), 'Granite', GRANITE, np.array(c)/2.4, (s*o, 0, 0))
    q = [(-1.4, 3.15), (3.4, .85)]; poly([(x(2.5), *q[0]), (x(2.85), *q[0]), (x(2.85), *q[1]), (x(2.5), *q[1])], 'Granite', GRANITE*1.1, np.array([(0, 0), (.15, 0), (.15, 2.), (0, 2.)]), (0, .5, 1)); poly([(x(2.5), 3.4, LOW), (x(2.85), 3.4, LOW), (x(2.85), 3.4, .85), (x(2.5), 3.4, .85)], 'Granite', GRANITE, np.array([(0, 0), (.15, 0), (.15, 1.7), (0, 1.7)]), (0, 1, 0))


def court():
    """The two walls beside the open court and the hall at its end, which swells out in the middle."""
    for s in (-1, 1):
        a, b = (s*S.COURT, S.HALL + .3), (s*S.COURT, S.WF); f = Face(b, a) if s < 0 else Face(a, b); u = f.y; H = []
        for z0, z1 in ((11.5, 12.95), (7.1, 9.7), (2.95, 5.5)):
            for y0, y1 in ((-15.1, -11.0), (-9.3, -5.2)): q = sorted((u(y0), u(y1))); H.append((q[0], q[1], z0, z1))
        panels(f, grid(f.long), S.JOINTS, H, wide=WIDE); [window(f, q, 3, 1 if q[3] - q[2] < 2 else [q[2] + 1.5]) for q in H]; plinth(f)
        c = Face((s*S.COURT, S.WF - .003), (s*26.8, S.WF - .003)) if s > 0 else Face((-26.8, S.WF - .003), (-S.COURT, S.WF - .003)); poly([c.p(0, S.FLOOR), c.p(c.long, S.FLOOR), c.p(c.long, 13.42), c.p(0, 13.42)], 'Panel', PANEL, look=c.out); plinth(c, S.FLOOR + .353, LOW, .0315)
    G = [LOW, S.FLOOR, 4.35, 6.3, 8.15]; w = S.COURT; y = S.HALL
    # left and right of the bulge
    for a, b in ((-w, -8.6), (8.6, w)): f = Face((a, y), (b, y)); glass(f, marks(0, f.long, 1.28), G, HALL, 0., bar=.10)
    L = [(-8.6, y), (-8.6, y - .9), (-4.4, y - .9)] + [(4.4*np.cos(t), y - .9 - 2.5*np.sin(t)) for t in np.linspace(np.pi, 0, 11)] + [(8.6, y - .9), (8.6, y)]; Q = [L[0]] + [q for p, q in zip(L[:-1], L[1:]) if np.hypot(q[0] - p[0], q[1] - p[1]) > .02]
    for i_, (a, b) in enumerate(zip(Q[:-1], Q[1:])): f = Face(a, b); n = max(1, round(f.long/1.2)); glass(f, np.linspace(0, f.long, n + 1), [G[0], *(np.array(G[1:]) + .003*(i_ % 2))], lambda i, j: int(dice.integers(16, 28)), 0., bar=.08, out=.046)
    for s in (-1, 1): c = [(4.62, y - .95), (4.62, y - 2.75), (6.6, y - 2.6), (8.57, y - 2.15), (8.57, y - .95)]; c = c if s > 0 else [(-p, q) for p, q in c[::-1]]; slab([(s*4.8, y - 2.55), (s*6.6, y - 2.4), (s*8.45, y - 2.), (s*8.45, y - .8), (s*4.8, y - .8)][::s], 4.66, 8.10, (.018, .02, .02), 'Frame'); [glass(f, marks(0, f.long, .62), np.array([4.66, 5.75, 8.12]) + .003*(i_ % 2), lambda i, j: int(dice.integers(28, 32)), 0., bar=.05) for i_, f in enumerate(Face(p, q) for p, q in zip(c[:-1], c[1:]))]; from_ = (s*6.8, y - 1.75); drum(from_, .32, S.FLOOR, 4.72, PANEL, 'Panel', 20)
    # the pale band above, a row of windows, the balcony over the bulge
    f = Face((-w, y - .12), (w, y - .12)); panels(f, grid(f.long), [8.12, 9.2, 10.25], (), wide=()); glass(Face((-w, y), (w, y)), marks(0, 2*w, 1.35), [10.2, 12.25], PIT, 0., bar=.08)
    B = [(9.2*np.cos(t), y - .2 - 3.35*np.sin(t)**.62) for t in np.linspace(np.pi, 0, 21)]
    for i, (a, b) in enumerate(zip(B[:-1], B[1:])): f = Face(a, b); panels(f, [0, f.long], [8.12, 9.2, 10.25]); railing(f, i)
    B = [(p*.985, y - .2 + (q - y + .2)*.965) for p, q in B]; slab(B, 8.13, 10.2, PANEL*.7, 'Panel')


def railing(f, k=0):
    for z in np.array([10.55, 10.8, 11.05, 11.3]) + .003*(k % 2): run(f, -.02, f.long + .02, z, .035, -.12, -.085, (.42, .40, .37))
    post(f, .05, 10.2, 11.305, .04, -.125, -.08, (.42, .40, .37))


def drum(c, r, z0, z1, tone, mat='Panel', n=28, joints=()):
    from curtain import unit
    a = np.linspace(0, 2*np.pi, n + 1); d = np.stack([np.cos(a), np.sin(a)], 1); c = np.array(c, float); Z = [z0, *joints, z1]
    for lo, hi in zip(Z[:-1], Z[1:]): lo, hi = lo + (.0 if lo == z0 else .012), hi - (.0 if hi == z1 else .012); A, B = [np.column_stack([c + d*r, np.full(n + 1, z)]) for z in (lo, hi)]; N = np.column_stack([d, 0*a]); k = np.arange(n); lay(mat, np.vstack([A, B]), np.vstack([N, N]), np.vstack([np.column_stack([k, k + 1, k + n + 2]), np.column_stack([k, k + n + 2, k + n + 1])]), np.vstack([np.column_stack([a*r/2.4, np.full(n + 1, z/2.4)]) for z in (lo, hi)]), tone)
    if joints: rr = r - .007; A, B = [np.column_stack([c + d*rr, np.full(n + 1, z)]) for z in (z0, z1)]; k = np.arange(n); lay('Dark', np.vstack([A, B]), np.vstack([np.column_stack([d, 0*a])]*2), np.vstack([np.column_stack([k, k + 1, k + n + 2]), np.column_stack([k, k + n + 2, k + n + 1])]), np.zeros((2*n + 2, 2)), (.03, .03, .028))


def sea():
    """The front to the sea: a high glass wall between a pier at the left end, as one sees it from the avenue at the right, and three rows of rooms."""
    f = Face((S.WX, S.WB), (-S.WX, S.WB)); u = f.x; pier, end = u(38.7), u(-31.); g = Face((38.7, S.WB), (-31., S.WB)); glass(g, marks(0, g.long, 1.22), [LOW, S.FLOOR + .1, 5.2, 8.3], HALL, -.15, bar=.10)
    e = Face((S.WX, S.WB), (38.7, S.WB)); panels(e, [0, e.long], [2.2, 4., 5.65, 7.05, 8.5, 10.8]); h = Face((38.7, S.WB), (-31., S.WB)); panels(h, grid(h.long), [8.3, 9.55, 10.8], wide=[9.55]); run(h, 0, h.long, 8.28, .12, -.3, .02, BAR)
    k = Face((S.WX, S.WB), (-31., S.WB)); glass(k, marks(.07, k.long, 1.5), [10.8, 13.05], PIT, -.25, bar=.08); poly([k.p(0, 10.8, .0), k.p(k.long, 10.8, .0), k.p(k.long, 10.8, -.4), k.p(0, 10.8, -.4)], 'Panel', PANEL, look=(0, 0, 1))
    r = Face((-31., S.WB), (-S.WX, S.WB)); H = [(a, b, z0, z1) for z0, z1 in ((11.5, 12.95), (7.1, 9.0), (3.0, 4.8)) for a, b in ((1.0, 3.2), (4.4, 7.6))]; panels(r, grid(r.long), S.JOINTS, H, wide=WIDE); [window(r, q, 2) for q in H]; plinth(r); plinth(e)
    for x, a, t in ((38.7, -.3, 10.8), (-31., -.3, 13.05)): s = 1 if x < 0 else -1; poly([(x, S.WB + a, LOW), (x, S.WB, LOW), (x, S.WB, t), (x, S.WB + a, t)], 'Panel', PANEL*.9, look=(s, 0, 0))
    for x in S.COLS: drum((x, S.COL_Y), S.COL_R, S.FLOOR - .1, S.SOFFIT + .1, PANEL*1.02, 'Panel', 32, [S.FLOOR + 1.5*i for i in range(1, 7)])


def build(): [front(s) for s in (-1, 1)]; [side(s) for s in (-1, 1)]; court(); sea()
