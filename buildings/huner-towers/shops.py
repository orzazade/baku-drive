"""The two storeys of shops under the towers: glass between round white columns, white and dark bands all round, a rail on the edge. raffle-tower/ uses this file too."""
import numpy as np
import curtain as cw, lattice, mason
from curtain import unit
from frame import Frame, poly_slab, round_post
from flats import glass, rail, louvres, grey, WHITE, LIGHT, SLATE, WOOD, ALU, LINE, BLACK, LOUVRE, STEEL, LAMP, SOFFIT
P = 9.84; DEEP = -3.; UP = (5.10, 7.86); LOW = 3.20
METAL, GRANITE = (.315, .305, .280), (.060, .058, .058)


def offset(line, d):
    """The outline (against the clock) moved outwards by d."""
    p = np.array(line, float); e = unit(np.roll(p, -1, 0) - p); n = np.stack([e[:, 1], -e[:, 0]], 1); a = np.roll(n, 1, 0); m = unit(a + n); return p + m*(d/(m*n).sum(1))[:, None]


def sides(line):
    p = np.array(line, float); q = np.roll(p, -1, 0); e = unit(q - p); return [(Frame(a, u, (u[1], -u[0])), float(np.linalg.norm(b - a))) for a, b, u in zip(p, q, e)]


def ring(line, r, belt=True, skirt=1.42):
    """All that runs round the house without a break. belt: the white band between the floors; skirt: how far the white edge of the roof reaches down."""
    f = Frame((0, 0), (1, 0), (0, 1)); S = lambda d, z0, z1, m, t: poly_slab(f, offset(line, d), z0, z1, m, t)
    S(.22, P - .52, P, 'Tile', WHITE); S(.05, P - .74, P - .50, 'Dark', (.05, .05, .052)); S(.15, P - skirt, P - .72, 'Tile', np.array(WHITE)*.98); S(0., UP[1] - .01, P - skirt + .02, 'Tile', SLATE)
    if not belt: S(0., LOW - .01, UP[0] + .01, 'Tile', np.array(SLATE)*1.05); S(-1.6, DEEP, P - .1, 'Dark', BLACK); return
    S(.12, 4.62, UP[0], 'Tile', WHITE); S(.03, 4.42, 4.64, 'Dark', (.05, .05, .052)); S(0., LOW - .01, 4.44, 'Tile', np.array(SLATE)*1.05); S(-1.6, DEEP, P - .1, 'Dark', BLACK)


def pane_row(f, a0, a1, z0, z1, n, kind, r, door=False):
    """Shop glass: a row of tall panes; upstairs the outer ones have a low wing, below a line at the height of the doors."""
    b = -.34; w = a1 - a0; narrow = min(.24*w, 1.25); A = np.linspace(a0, a1, n + 1) if n < 3 else np.array([a0, a0 + narrow, *np.linspace(a0 + narrow, a1 - narrow, n - 1)[1:-1], a1 - narrow, a1]); F = f.face(b); lattice.panes(F, A, [z0], [z1], tone=(.62, .64, .64) if door else (.72, .76, .76), tilt=.0016, bow=.002, even=.10, kind='bare' if door or kind == 'bare' else 'room')
    M = A.copy(); M[0] += .04; M[-1] -= .04; lattice.uprights(F, M, [z0], [z1], .085, .07, .08, tone=LINE); lattice.ledges(F, A, [z0 + .05, z1 - .05], .10, .082, .08, tone=LINE)
    if not door:
        for u, v in ((A[0], A[1]), (A[-2], A[-1])) if n > 2 else (): lattice.ledges(F, np.array([u + .05, v - .05]), [z0 + .92], .07, .06, .08, tone=LINE)
    else:
        t = z0 + 2.25; lattice.ledges(F, A, [t], .09, .066, .08, tone=LINE); k = len(A)//2 - 1; u, v = A[k], A[k + 1]; m = (u + v)/2; f.box([u + .05, m - .05, v - .12], [u + .12, m + .05, v - .05], b - .02, b + .10, z0, t, 'Frame', LINE); f.box(m - .11, m - .07, b + .10, b + .15, z0 + .8, z0 + 1.5, 'Rail', STEEL)


def shop_side(f, L, up, low, r, foot=lambda a: 0., white=((0., 2.4),), skip=()):
    """One side. up, low: (kind, from, to[, panes]) with kind G glass, C round column, X louvres, N niche with a door, D grey door. white: pale stretches of the wall. skip: stretches where something else stands."""
    def strip(items, z0, z1, ground):
        at, tiny = 0., .008*(L*7 % 1)                           # so that two sides never share a level at their corner
        for it in sorted([*items, *[('-', a, b) for a, b in skip]], key=lambda q: q[1]) + [(None, L, L)]:
            k, a0, a1 = it[:3]
            if a0 - at > .015:
                marks = [at] + sorted(x for w in white for x in w if at + .03 < x < a0 - .03) + [a0]
                for u, v in zip(marks[:-1], marks[1:]): pale = any(w[0] - .01 <= (u + v)/2 <= w[1] + .01 for w in white); f.box(u, v, -.55, -.002 if not pale else .035, DEEP if ground else z0 - .02 - tiny, z1 + .015 + tiny, 'Tile', grey(WHITE if pale else SLATE, r, .02))
            at = a1
            if k is None: return
            if k == '-': continue
            g = foot((a0 + a1)/2) if ground else z0 - .01
            if ground: f.box(a0 + .003, a1 - .003, -.60, -.02 if k != 'C' else -.10, DEEP, g + .07, 'Tile', (.26, .255, .245)); g += .06
            if k == 'G': pane_row(f, a0, a1, g, z1 + .01, it[3] if len(it) > 3 else 3, 'room', r, ground); f.box(a0, a1, -.55, -.38, z1 - .02, z1 + .03, 'Frame', LINE)
            elif k == 'C': m = (a0 + a1)/2; q = (a1 - a0)/2 - .01; round_post(f, m, -q - .012, [(q, g - .02), (q, z1 + .015)], 24, 'Metal', (.50, .50, .49)); f.box(a0, a1, -.95, -q - .15, g - .02, z1 + .015, 'Tile', np.array(WHITE)*.85)
            elif k == 'X': louvres(f, a0, a1, g, z1, max(1, round((a1 - a0)/1.5)))
            elif k in 'ND': f.box(a0, a1, -1.35 if k == 'N' else -.35, -1.25 if k == 'N' else -.25, g - .02, 2.45, 'Frame', (.10, .10, .105)); f.box(a0, a1, -.55, .035 if any(w[0] <= (a0 + a1)/2 <= w[1] for w in white) else -.002, 2.43, z1 + .02, 'Tile', grey(WHITE if any(w[0] <= (a0 + a1)/2 <= w[1] for w in white) else SLATE, r)); f.box([a0 - .3, a1], [a0, a1 + .3], -1.4, -.5, g - .05, 2.5, 'Tile', LIGHT) if k == 'N' else None; f.box(a0 + .1, a0 + .14, -1.25 if k == 'N' else -.25, -1.19 if k == 'N' else -.19, g + .9, g + 1.2, 'Rail', STEEL)
            if ground and k == 'G' and a1 - a0 > 3.8: f.box(a0 + .05, a0 + 1.35, -.02, .03, 3.40, 3.95, 'Frame', np.array(LOUVRE)*1.2)
    strip(up, *UP, False); strip(low, DEEP, LOW, True)


def seam_portal(f, a0, r, foot=0.):
    """The entrance on the street: a block of grey metal with three deep bays that open to one side, a roof over the door. 18.16 m wide."""
    F, B, top, soffit = 1.0, -.30, 10.70, 9.0; W = 18.16; m = lambda s=.02: grey(METAL, r, s); bays = ((1.36, 5.86, 1.56, 4.70, 3), (6.46, 12.96, 6.66, 11.76, 4), (13.56, 17.96, 13.76, 16.76, 3))
    f.box(a0, a0 + W, -.6, F, soffit, top, 'Metal', m()); s = np.arange(a0 + .9, a0 + W - .3, .92); f.box(s - .012, s + .012, F - .01, F + .035, soffit + .01, top - .05, 'Metal', np.array(METAL)*.8); f.box(a0 - .03, a0 + W + .03, -.65, F + .05, top - .01, top + .06, 'Metal', np.array(METAL)*1.15)
    at = 0.
    for u0, u1, w0, w1, n in (*bays, (W, W, 0, 0, 0)):
        f.box(a0 + at, a0 + u0, -.6, F, DEEP, soffit + .02, 'Metal', m()); at = u1
        if u0 == W: break
        g = foot + .06; f.box(a0 + u0, a0 + w0, -.6, B + .12, DEEP, soffit, 'Metal', m()); f.box(a0 + u0, a0 + u1, -.6, F - .02, DEEP, g, 'Tile', (.26, .255, .245)); A = np.linspace(a0 + w0, a0 + w1, n + 1); Fc = f.face(B); lattice.panes(Fc, A, [g, 3.2, 4.65], [3.2, 4.65, 7.95], tone=(.62, .64, .64), kind=['bare', 'strip', 'room'], tilt=.0016, even=.08); M = A.copy(); M[0] += .04; M[-1] -= .04; lattice.uprights(Fc, M, [g], [7.95], .08, .07, .08, tone=LINE); lattice.ledges(Fc, A, [g + .05, 3.2, 4.65, 7.885], .10, .082, .08, tone=LINE)
        f.box(A[:-1] + .05, A[1:] - .05, B - .02, B + .035, 3.26, 4.59, 'Glazing', (.22, .30, .29))
        f.hexa([[(a0 + w1, B - .05, g - .05), (a0 + u1, F - .015, g - .05), (a0 + u1 + .01, -.6, g - .05), (a0 + w1, -.6, g - .05)]], [[(a0 + w1, B - .05, soffit + .01), (a0 + u1, F - .015, soffit + .01), (a0 + u1 + .01, -.6, soffit + .01), (a0 + w1, -.6, soffit + .01)]], 'Metal', np.array(ALU)*.80)
        f.hexa([[(a0 + u0, B - .1, 7.93), (a0 + u1, B - .1, 7.93), (a0 + u1, F - .02, soffit - .02), (a0 + u0, F - .02, soffit - .02)]], [[(a0 + u0, B - .1, soffit + .03), (a0 + u1, B - .1, soffit + .03), (a0 + u1, F - .02, soffit + .02), (a0 + u0, F - .02, soffit + .02)]], 'Metal', np.array(SOFFIT)*.95)
    f.box(a0 + 6.5, a0 + 14.6, F + .04, F + 1.7, 4.38, 4.80, 'Metal', ALU); f.box(a0 + 6.7, a0 + 14.4, F + .1, F + 1.5, 4.35, 4.40, 'Metal', np.array(ALU)*.6); f.box(a0 + 6.7, a0 + 11.7, B + .1, F + .06, 4.42, 4.76, 'Metal', ALU)
    c = a0 + 9.2; f.box([c - 1.1, c - .05, c + 1.0], [c - 1.0, c + .05, c + 1.1], B - .02, B + .13, foot, 2.5, 'Frame', LINE); f.box(c - 1.1, c + 1.1, B - .02, B + .13, 2.42, 2.55, 'Frame', LINE); f.box([c - .14, c + .10], [c - .10, c + .14], B + .13, B + .18, foot + .8, foot + 1.6, 'Rail', STEEL)


def stone_portal(f, a0, r, foot=0., W=11.4):
    """The entrance at the back: a frame of dark granite, two storeys of glass, a thin roof."""
    F, B, top = .75, -.25, 11.15; o0, o1 = 2.35, W - 2.35; g = foot + .06; t = grey(GRANITE, r)
    f.box([a0, a0 + o1], [a0 + o0, a0 + W], -.6, F, DEEP, top, 'Tile', t); f.box(a0 + o0 - .01, a0 + o1 + .01, -.6, F - .004, 8.55, top - .004, 'Tile', t); f.box(a0 + o0, a0 + o1, -.6, F - .05, DEEP, g, 'Tile', (.20, .195, .19)); f.box(a0 + o0 - .01, a0 + o1 + .01, -.6, F - .06, 4.1, 4.72, 'Tile', np.array(t)*1.1)
    A = np.linspace(a0 + o0, a0 + o1, 4); q = f.face(B); lattice.panes(q, A, [g, 2.6, 4.7, 5.6], [2.6, 4.12, 5.6, 8.57], tone=(.7, .73, .73), kind=['bare', 'bare', 'strip', 'room'], tilt=.0016, even=.08); M = A.copy(); M[0] += .05; M[-1] -= .05; lattice.uprights(q, M, [g, 4.7], [4.12, 8.57], .09, .08, .08, tone=LINE); lattice.ledges(q, A, [g + .05, 2.6, 4.07, 4.76, 5.6, 8.5], .10, .092, .08, tone=LINE)
    c = a0 + W/2; f.box([c - .05, c - .16, c + .10], [c + .05, c - .10, c + .16], [B - .02, B + .10, B + .10], [B + .11, B + .16, B + .16], [foot, foot + .8, foot + .8], [2.6, foot + 1.7, foot + 1.7], 'Frame', LINE); f.box(a0 - .15, a0 + W + .15, F + .003, F + 1.65, 4.28, 4.62, 'Metal', ALU); f.box(a0 + .1, a0 + W - .1, F + .06, F + 1.5, 4.25, 4.30, 'Metal', np.array(ALU)*.55)


def edge_rail(line, r, gaps=(), lift=0.):
    """Steel rail behind the edge of the roof. gaps: (side, from, to) left free. lift: each side stands so much higher than the one before, so that tubes do not meet in one plane."""
    q = offset(line, -.28)
    for i, (f, L) in enumerate(sides(q)):
        cut = sorted((a, b) for k, a, b in gaps if k == i); at = 0.
        for a, b in [*cut, (L, L)]:
            if a - at > .3: rail(f, at + (.0 if at == 0. else .05), a - (.0 if a == L else .05), 0., P + lift*i, .74, n=4)
            at = b


def rhythm(a0, a1, bay=5.5, col=1.0):
    """Glass and columns in turn from a0 to a1."""
    n = max(1, round((a1 - a0 + col)/(bay + col))); w = (a1 - a0 + col)/n - col; out = []
    for i in range(n):
        s = a0 + i*(w + col); out.append(('G', s, s + w, 3))
        if i < n - 1: out.append(('C', s + w, s + w + col))
    return out
