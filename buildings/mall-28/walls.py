"""The stone walls with their pilasters and high openings, the slate storey over them, and the open terrace on the side of the square."""
import numpy as np
import shape as S
import curtain as cw
import lit
from curtain import unit
from shape import P, UP, LOW, Side, wall, rim, block, quad, poly

STONE, PALE, SLATE, STEEL, LED, GREY = (.600, .478, .375), (.64, .525, .425), (.160, .192, .225), (.27, .30, .33), (.016, .021, .029), (.40, .43, .45)
W2, JAMB, DEEP = 2.16, .20, .34            # half an opening, its metal frame, how deep the filling lies


def tone(c, s=.03): return np.array(c)*(1 + cw.rng.normal(0, s))


def show(s, a0, a1, z0, z1, d, uv, cols=1, t=1.):
    """A lit picture in panes, each a hair askew. uv: its four corners in the picture, low left first."""
    r = cw.rng; A = np.linspace(a0, a1, cols + 1); uv = np.array(uv)
    for i in range(cols): u = uv[0, 0] + (uv[1, 0] - uv[0, 0])*np.array([i, i + 1])/cols; e = r.uniform(-.003, .003, 2); cw.lay('Lit', [s(A[i], z0, d + e[0]), s(A[i + 1], z0, d - e[0]), s(A[i + 1], z1, d - e[1]), s(A[i], z1, d + e[1])], [s.n]*4, [(0, 1, 2), (0, 2, 3)], [(u[0], uv[0, 1]), (u[1], uv[0, 1]), (u[1], uv[2, 1]), (u[0], uv[2, 1])], (t,)*3)


def glass(s, a0, a1, z0, z1, d, cols=1, kind='room', t=1., bar=.07, pic=None):
    """Panes with their bars, standing at the depth d. pic: a lit picture in them (corners of it) instead of a room."""
    w = cw.flat_wall((s(a0, z0, d), s(a1, z0, d), s(a1, z1, d), s(a0, z1, d)), s.n); wide = (a1 - a0)/cols
    if pic is not None: show(s, a0, a1, z0, z1, d, pic, cols)
    else: cw.panes(w, wide, z0, z1, kind=kind, tilt=.0025, tone=(t,)*3)
    cw.uprights(w, wide, z0, z1, face=bar, out=.06, tone=STEEL)
    for z, o in ((z0, .070), (z1 + .004, .066)): block(s, a0, a1, z - .05, z + .05, d - .05, d + o, 'Frame', STEEL, skip='lr')


def frame(s, h, d, wide=JAMB, out=.07, mat='Frame', t=STEEL, foot=False):
    """A metal frame round an opening, lying on the stone."""
    a0, a1, z0, z1 = h; block(s, a0 - wide, a0, z0, z1, d, d + out, mat, t, skip='b'); block(s, a1, a1 + wide, z0, z1, d, d + out, mat, t, skip='b'); block(s, a0 - wide, a1 + wide, z1, z1 + wide, d, d + out, mat, t)
    if foot: block(s, a0 - wide, a1 + wide, z0 - wide, z0, d, d + out, mat, t)


def opening(s, c, kind, half=W2, k=0):
    """What stands in a high opening: a big screen that is on, lit shop windows on two floors, or louvres with windows over them. k: which pictures."""
    low, up = lit.LOWER[k % 12], lit.UPPER[k % 4]
    h = (c - half, c + half, .10, S.GLASS1); rim(s, h, 0., -DEEP - .1, 'Frame', np.array(STEEL)*.8); frame(s, h, 0.); a0, a1, z0, z1 = h; r = cw.rng
    if kind == 'screen':
        poly(s, [(a0, z0), (a1, z0), (a1, z1), (a0, z1)], -DEEP - .02, 'Dark', LED); show(s, a0 + .02, a1 - .02, z0 + .02, z1 - .02, -DEEP + .03, lit.uv(lit.SCREEN[k % 3]))
        for z in np.linspace(z0, z1, 13)[1:-1]: block(s, a0, a1, z - .004, z + .004, -DEEP, -DEEP + .034, 'Dark', LED, skip='lr')          # the seams of its boxes
        return
    block(s, a0, a1, 6.80, 8.0, -DEEP - .1, -DEEP + .10, 'Slate', tone(STEEL, .05), skip='lr')
    two = half > 1.5
    if kind != 'louvre': poly(s, [(a0, z0), (a1, z0), (a1, z1), (a0, z1)], -DEEP - .09, 'Dark', (.012, .013, .015))
    if kind == 'louvre':
        poly(s, [(a0, z0), (a1, z0), (a1, 6.8), (a0, 6.8)], -DEEP - .08, 'Dark', (.012, .013, .015))
        for z in np.arange(z0 + .12, 6.72, .16): cw.strip([s(a0, z, -DEEP), s(a1, z, -DEEP)], [unit(UP + s.n*.9)]*2, [unit(s.n - UP*.9)]*2, ((-.012, .012), (-.07, .07)), mat='Frame', tone=np.array(STEEL)*.55, caps=False)
        for a in ((a0 + a1)/2,) if two else (): block(s, a - .06, a + .06, z0, 6.8, -DEEP - .08, -DEEP + .12, 'Frame', np.array(STEEL)*.7, skip='b')
        block(s, a0, a1, 3.45, 3.60, -DEEP - .08, -DEEP + .11, 'Frame', np.array(STEEL)*.7, skip='lr')
    else:
        q = lambda z: (z - z0 - .05)/(6.75 - z0); side = (0., 1.) if two else (.31, .69)
        for a, b in ((z0 + .05, 4.69), (4.69, 6.80)): glass(s, a0, a1, a, b, -DEEP, 2 if two else 1, pic=lit.uv(low, *side, q(a), q(b)))
    if two:
        m = (a0 + a1)/2; block(s, m - .27, m + .27, 8.0, z1, -DEEP - .1, -DEEP + .10, 'Slate', tone(STEEL, .05), skip='tb')
        for a, b in ((a0, m - .27), (m + .27, a1)): glass(s, a, b, 8.05, z1 - .05, -DEEP, 1, pic=lit.uv(up, (a - a0)/(a1 - a0), (b - a0)/(a1 - a0)))
    else: glass(s, a0, a1, 8.05, z1 - .05, -DEEP, 1, pic=lit.uv(up, .06, .44))


def pilaster(s, c, top, half=1.17, out=.34, cap=False):
    """A flat pier with a narrow groove down its middle and a lamp at the head of the groove."""
    t = tone(PALE, .015); g, lamp = .15, top - 1.15
    for a, b, k in ((c - half, c - g, 'tr'), (c + g, c + half, 'tl')): block(s, a, b, LOW, lamp, 0, out, 'Stone', t, skip=k + 'b')
    block(s, c - half, c + half, lamp, top, 0, out, 'Stone', t, skip='b' if cap else 'bt'); poly(s, [(c - g, LOW), (c + g, LOW), (c + g, lamp), (c - g, lamp)], out - .14, 'Stone', np.array(t)*.72)
    for a, f in ((c - g, s.u), (c + g, -s.u)): quad([s(a, LOW, out), s(a, lamp, out), s(a, lamp, out - .14), s(a, LOW, out - .14)], f, 'Stone', np.array(t)*.8)
    quad([s(c - g, lamp, out), s(c + g, lamp, out), s(c + g, lamp, out - .14), s(c - g, lamp, out - .14)], -UP, 'Stone', np.array(t)*.6); block(s, c - .09, c + .09, lamp - .55, lamp - .08, out - .14, out - .02, 'Frame', (.32, .33, .34))
    if cap: block(s, c - half - .05, c + half + .05, top, top + .10, -.42, out + .06, 'Stone', PALE)


def attic(s, a0, a1, marks, ends=(), low=0.):
    """The slate storey: set back a little, windows in pairs with a stone frame. marks: middles of the pairs; ends: single windows."""
    d = -.36; r = cw.rng; H = [(c - 2.62, c + 2.62, S.STRING, 17.50) for c in marks] + [(c - .95, c + .95, S.STRING, 17.50) for c in ends]
    wall(s, a0, a1, S.STRING - .05, S.ATTIC - .16, d, H, 'Slate', SLATE)
    for (h0, h1, z0, z1) in H:
        t = tone(PALE, .015); W = [(h0 + .30, h0 + 2.34), (h1 - 2.34, h1 - .30)] if h1 - h0 > 3 else [(h0 + .25, h1 - .25)]; wall(s, h0, h1, z0, z1, d + .22, [(a, b, 14.92, 17.14) for a, b in W], 'Stone', t)
        for a, f in ((h0, -s.u), (h1, s.u)): quad([s(a, z0, d), s(a, z0, d + .22), s(a, z1, d + .22), s(a, z1, d)], f, 'Stone', t)
        block(s, h0 - .28, h1 + .28, 17.50, 17.84, d, d + .52, 'Stone', PALE)
        for a, b in W: rim(s, (a, b, 14.92, 17.14), d + .22, d - .02, 'Stone', np.array(t)*.85); glass(s, a, b, 14.97, 17.09, d, 2, kind='bare' if r.random() < .5 else 'room', t=r.uniform(.6, 1.05))
    block(s, a0, a1, S.ATTIC - .16 - low, S.ATTIC - low, d - .45, d + .10, 'Frame', (.36, .40, .44)); quad([s(a0, S.ROOF, d - .45), s(a1, S.ROOF, d - .45), s(a1, S.ATTIC, d - .45), s(a0, S.ATTIC, d - .45)], -s.n, 'Frame', (.33, .36, .39))


def string(s, a0, a1, skip='', low=0.): block(s, a0, a1, S.BAND - low, S.STRING - low, -.40, .52, 'Stone', PALE, skip=skip)


def run(s, kinds, n=8, a0=0., a1=None, first=0):
    """A whole wall: n bays, half bays with a narrow window at both ends."""
    a1 = s.L if a1 is None else a1; m = (a0 + a1)/2; C = [m + (i - (n - 1)/2)*P for i in range(n)]; B = [m + (i - n/2)*P for i in range(n + 1)]; E = [(B[0] - 1.17 + a0)/2, (B[-1] + 1.17 + a1)/2]; e = (B[0] - 1.17 - a0)/2; narrow = e > 1.05
    H = [(c - W2, c + W2, .10, S.GLASS1) for c in C] + ([(c - .74, c + .74, .10, S.GLASS1) for c in E] if narrow else []); wall(s, a0, a1, LOW, S.BAND, 0., H, 'Stone', STONE)
    for i, c in enumerate(C): opening(s, c, kinds[i % len(kinds)], k=first + i*(1 if kinds[i % len(kinds)] == 'screen' else 5))
    for i, c in enumerate(E if narrow else ()): opening(s, c, 'window' if 'screen' in kinds else kinds[0], .74, first + 3 + 4*i)
    return C, B, E if narrow else []


def east():
    """The side of the square."""
    s = Side((S.EAST, S.TOWERS['SE'][3]), (S.EAST, S.TOWERS['NE'][2])); m = s.L/2; C, B, E = run(s, ['window', 'screen', 'window', 'window', 'window', 'screen', 'window', 'window'], first=1); i, j = 2, 6
    for k, b in enumerate(B): pilaster(s, b, S.FASCIA0 if k in (i, j) else S.CAP if i < k < j else S.BAND, cap=i < k < j)
    for a, b, c, e in ((0, B[i] - 1.17, C[:2], E[:1]), (B[j] + 1.17, s.L, C[6:], E[1:])): string(s, a, b, 'l' if a == 0 else 'r'); attic(s, a, b, c, e)
    # the two high piers beside the terrace, from the wall up to the roof, and the cheeks behind them
    y = lambda a: S.TOWERS['SE'][3] + a
    for b, w in ((B[i], 1), (B[j], -1)):
        wall(s, b - 1.17, b + 1.17, S.BAND, S.FASCIA0, 0., (), 'Stone', PALE); quad([s(b - w*1.17, S.STRING - .6, 0), s(b - w*1.17, S.FASCIA0, 0), s(b - w*1.17, S.FASCIA0, -10.5), s(b - w*1.17, S.STRING - .6, -10.5)], -s.u*w, 'Slate', SLATE); a = b + w*1.17
        quad([s(a, 12.9, 0), s(a, S.FASCIA0, 0), s(a, S.FASCIA0, -9.2), s(a, 12.9, -9.2)], s.u*w, 'Stone', np.array(STONE)*.95, uv=np.array([(0, 12.9), (0, S.FASCIA0), (9.2, S.FASCIA0), (9.2, 12.9)])/4.8)
    terrace(s, B[i] + 1.17, B[j] - 1.17, [C[k] for k in range(2, 6)], B[i + 1:j])


def terrace(s, a0, a1, feet, piers):
    """The open terrace: parapet, floor, pairs of leaning struts, the bent glass wall behind, the ceiling with its lamps."""
    r = cw.rng; T = 13.95; edges = [a0] + [v for b in piers for v in (b - 1.17, b + 1.17)] + [a1]; Q = lambda a, z, d: s(a, z, d)
    for p, q in zip(edges[::2], edges[1::2]): block(s, p, q, S.BAND - .30, T, -.36, .06, 'Stone', PALE)
    for b in piers: block(s, b - 1.17, b + 1.17, S.BAND - .30, S.CAP, -.36, 0., 'Stone', PALE, skip='fb')
    quad([Q(a0, T - .9, -.36), Q(a1, T - .9, -.36), Q(a1, S.BAND - .3, -.36), Q(a0, S.BAND - .3, -.36)], -s.n, 'Stone', STONE)
    Y = np.array([p[0] for p in S.SILL]); X = np.array([p[1] for p in S.SILL]); A = Y - S.TOWERS['SE'][3]; A[0], A[-1] = a0 - .1, a1 + .1; G = np.stack([S.EAST*0 + X, Y, Y*0], 1); G[0, 1], G[-1, 1] = s(A[0], 0)[1], s(A[-1], 0)[1]
    fl = np.concatenate([G[:, :2], [s(a1, 0, -.3)[:2] + [0, .1], s(a0, 0, -.3)[:2] - [0, .1]]]); cw.top(fl[::-1], 13.05, 'Roof', (.30, .29, .27)); cw.top(np.concatenate([G[:, :2], [s(a1, 0, .1)[:2] + [0, .1], s(a0, 0, .1)[:2] - [0, .1]]])[::-1], S.FASCIA0 - .02, 'White', (.60, .61, .61), up=False)
    for p, q in zip(G[:-1], G[1:]):
        w = Side(p[:2], q[:2]); n = max(1, round(w.L/1.75))
        for z0, z1 in ((13.1, 15.4), (15.4, 18.6), (18.6, S.FASCIA0 - .06)):          # the lit cafe behind it, one picture for every 15 m
            f = lambda y: (y - G[0, 1])/15.4 % 1; u0, u1 = f(p[1]), f(q[1]); u1 = u1 if u1 > u0 else 1.; v = lambda z: (z - 13.1)/(S.FASCIA0 - 13.16); glass(w, 0, w.L, z0, z1, 0., n, bar=.08, pic=lit.uv(lit.CAFE, u0, u1, v(z0), v(z1)))
        cw.strip([[*q[:2], 13.05], [*q[:2], S.FASCIA0]], [w.u]*2, [w.n]*2, ((-.09, .09), (-.02, .14)), mat='Frame', tone=STEEL)
    for c in feet:                                                       # struts
        f = s(c, T - .25, -.75)
        for m in (-1, 1): h = s(c + m*1.92, S.FASCIA0, -.62); t = unit(h - f); e = unit(np.cross(t, s.n)); k = np.linspace(0, 2*np.pi, 11)[:-1]; o = np.cos(k)[:, None]*e + np.sin(k)[:, None]*unit(np.cross(e, t)); tube(f + m*s.u*.16, h, o, .13, (.50, .51, .52))
        block(s, c - .42, c + .42, 13.05, T - .1, -1.0, -.5, 'Frame', (.30, .31, .32), skip='b')
    for a in np.linspace(a0 + 1.9, a1 - 1.9, 8):                         # lamps in the ceiling
        for d in (-1.7, -4.0): block(s, a - .10, a + .10, S.FASCIA0 - .06, S.FASCIA0 - .01, d - .1, d + .1, 'White', (.95, .95, .93), skip='t')
    for p, q in zip(edges[::2], edges[1::2]):                            # rail and plants along the edge
        cw.strip([s(p, T + .56, -.2), s(q, T + .56, -.2)], [UP]*2, [s.n]*2, ((-.03, .03), (-.03, .03)), tone=(.35, .36, .37)); m = max(1, round((q - p)/1.4)); a = p + .5
        for i in range(m): cw.strip([s(p + (q - p)*i/m + .02, T, -.2), s(p + (q - p)*(i + 1)/m - .02, T, -.2)], [UP]*2, [s.n]*2, ((-.02, .54), (-.008, .008)), mat='Glass', tone=(.62, .74, .72))          # a rail of glass
        while a < q - .9:
            l = r.uniform(.6, 1.2); h = r.uniform(.35, .75); hedge(s, a, a + l, T - .55, T + h - .1, -1.05, -.42); a += l + r.uniform(.0, .9)


def tube(a, b, ring, r, t, mat='Frame'):
    n = len(ring); V = np.concatenate([a + ring*r, b + ring*r]); F = [f for i in range(n) for j in [(i + 1) % n] for f in ([i, j, n + j], [i, n + j, n + i])]; g = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])
    cw.lay(mat, V, np.concatenate([ring, ring]), F if g@(ring[0] + ring[1]) > 0 else [f[::-1] for f in F], np.zeros((2*n, 2)), t)


def hedge(s, a0, a1, z0, z1, d0, d1):
    """A low plant: a rough block of leaves."""
    r = cw.rng; A, D = np.linspace(a0, a1, 6), np.linspace(d0, d1, 4); g = np.array([.030, .052, .018])*r.uniform(.7, 1.4); top = lambda i, j: s(A[i], z1 - r.uniform(0, .22) - (.18 if i in (0, 5) or j in (0, 3) else 0), D[j]); T = [[top(i, j) for j in range(4)] for i in range(6)]
    for i in range(5):
        for j in range(3): quad([T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1]], UP, 'Dark', g*r.uniform(.7, 1.4))
        for j, f in ((0, -s.n), (3, s.n)): quad([s(A[i], z0, D[j]), s(A[i + 1], z0, D[j]), T[i + 1][j], T[i][j]], f, 'Dark', g*r.uniform(.6, 1.2))
    for i, f in ((0, -s.u), (5, s.u)):
        for j in range(3): quad([s(A[i], z0, D[j]), s(A[i], z0, D[j + 1]), T[i][j + 1], T[i][j]], f, 'Dark', g*r.uniform(.6, 1.2))


def long(s, kinds, first):
    """The two long sides on the streets: bays from tower to tower under the slate storey."""
    C, B, E = run(s, kinds, first=first); [pilaster(s, b, S.BAND) for b in B]; string(s, 0, s.L, 'lr'); attic(s, 0, s.L, C, E)


def west():
    """The back towards the yard of the bank: plain stone, blind fields, two gates for deliveries."""
    W = S.WEST[::-1]; N = W + [(S.TOWERS['SW'][0], S.SOUTH)]; U = [unit(np.subtract(q, p)) for p, q in zip(N[:-1], N[1:])]; K = [0.] + [np.tan(np.arcsin(u[0]*v[1] - u[1]*v[0])/2) for u, v in zip(U[:-1], U[1:])]      # how sharp every corner is, so that the parts before and behind the wall meet
    for i, (p, q) in enumerate(zip(W[:-1], W[1:])):
        s = Side(p, q)
        if s.L < 5: wall(s, 0, s.L, LOW, S.BAND, 0., (), 'Stone', STONE)
        elif s.L < 20: wall(s, 0, s.L, LOW, S.BAND, 0., (), 'Stone', STONE)
        else:
            n = 8; w = s.L/n; C = [(k + .5)*w for k in range(n)]; gate = (2, 5); H = [(c - 2.4, c + 2.4, 0. if k in gate else 5.2, 4.4 if k in gate else 11.4) for k, c in enumerate(C)]; wall(s, 0, s.L, LOW, S.BAND, 0., H, 'Stone', STONE)
            for k, h in enumerate(H):
                rim(s, h, 0., -.22, 'Stone', np.array(STONE)*.8, skip=(2,) if k in gate else ()); a0, a1, z0, z1 = h
                if k in gate:
                    for z in np.arange(0, 4.4, .55): poly(s, [(a0, z), (a1, z), (a1, min(z + .53, z1)), (a0, min(z + .53, z1))], -.20, 'Frame', tone(GREY, .02))
                    poly(s, [(a0, LOW), (a1, LOW), (a1, z1), (a0, z1)], -.22, 'Dark', (.01, .01, .012))
                else: poly(s, [(a0, z0), (a1, z0), (a1, z1), (a0, z1)], -.22, 'Slate', tone(SLATE, .05))
            for k in range(1, n): pilaster(s, k*w, S.BAND, half=.8, out=.26)
        k0, k1 = K[i], K[i + 1]; string(s, -.52*k0, s.L + .52*k1, low=.004*(i % 2)); attic_plain(s, .36*k0, s.L - .36*k1, .004*(i % 2))
    s = Side(S.WEST[0], (S.TOWERS['SW'][0], S.SOUTH)); wall(s, 0, s.L, LOW, S.BAND, 0., [(c - W2, c + W2, .10, S.GLASS1) for c in (4.3, 12.2)], 'Stone', STONE); [opening(s, c, 'louvre') for c in (4.3, 12.2)]; pilaster(s, 8.25, S.BAND); string(s, -.52*K[3], s.L, low=.008); attic(s, .36*K[3], s.L, (4.3, 12.2), low=.008)


def attic_plain(s, a0, a1, low):
    d = -.36; wall(s, a0, a1, S.STRING - .05, S.ATTIC - .16, d, (), 'Slate', SLATE); block(s, a0, a1, S.ATTIC - .16 - low, S.ATTIC - low, d - .45, d + .10, 'Frame', (.36, .40, .44)); quad([s(a0, S.ROOF, d - .45), s(a1, S.ROOF, d - .45), s(a1, S.ATTIC, d - .45), s(a0, S.ATTIC, d - .45)], -s.n, 'Frame', (.33, .36, .39))


def build():
    east(); T = S.TOWERS; long(Side((T['SW'][1], S.SOUTH), (T['SE'][0], S.SOUTH)), ['window'], 6); long(Side((T['NE'][0], S.NORTH), (T['NW'][1], S.NORTH)), ['louvre', 'window'], 2); west()
