"""The Heydar Aliyev Palace, plate by plate. Sizes are in sizes.py; x to the right, Y to the back from the front frame, z up. Every part is a closed body; plates hang on it."""
import numpy as np
from math import pi, hypot
import mason as m
import cladding as c
from cladding import plates, body, grid, lines, box, boxes, beam, sheet, clip, unit
from sizes import *

CREAM = np.array([.735, .670, .525]); CORE = CREAM*.42; WHITE = np.array([.74, .73, .69]); RED = np.array([.380, .055, .020]); PINK = np.array([.720, .620, .505])
BROWN = np.array([.125, .092, .077]); GREY = np.array([.545, .515, .425]); PAVE = np.array([.54, .50, .41]); FRAME = np.array([.66, .61, .49]); BLACK = np.array([.022, .024, .024]); STEEL = np.array([.55, .55, .54])
AQUA = np.array([.33, .61, .55]); GLASSY = np.array([.010, .022, .018]); ZINC = np.array([.50, .53, .53]); LETTER = np.array([.40, .385, .34])
R = lambda: c.dice


def shades(base, n, even=.035, warm=.010):
    """n stones of nearly one colour."""
    r = R(); q = 1 + r.normal(0, even, n); w = r.normal(0, warm, n); return np.asarray(base)*np.stack([q*(1 + w), q, q*(1 - 1.4*w)], 1)


def stone(Q, base=CREAM, even=.011, **k):          # the slabs are cut flat and nearly alike: from the square one sees level lines, no chequers
    k.setdefault('gap', .004); k.setdefault('bevel', .003); plates(Q, shades(base, len(Q), even), **k)


LEVEL = -OUT[1]/DOWN[1]          # going in by d (below zero), the slope is met at one level when its length changes by d*LEVEL


# ---------------------------------------------------------------------------------------------------------------- the two great side walls
def flank(k):
    at = lambda a, b, t: (k*(half(a) - t), a, b)             # t: 0 the outer face, WALL the inner one
    s = lambda q: q if k > 0 else [p[::-1] for p in q]          # against the clock seen from outside; right and left are mirrors
    face = lambda t: (lambda a, b: at(a, b, t))
    low = lambda a, d=0.: under(a) + d
    backy = lambda z, d=0.: YK + (ZK - z)/np.tan(LEAN) - d/np.sin(LEAN)
    e = .045
    line = [(e, PIER + e), (e, TOP - .02), (YK, ZK - .06), (backy(FLANK_END + e, e), FLANK_END + e), (50, FLANK_END + e), (50, 1.7), (UNDER_END, 1.7), (UNDER_END, FLOOR + .06)]
    body(line, at, .012, WALL - .035, CORE)
    # smooth plates before and behind the strips
    front = [(0, low(0)), (5.62, low(5.62)), (5.62, top(5.62)), (0, top(0))]
    zs = np.concatenate([np.arange(PIER, TOP, (TOP - PIER)/11), [TOP, TOP + .69]]); zlow = np.arange(PIER - .678*3, PIER - .01, .678)
    stone(s(grid([0, 2.8, 5.62], np.unique(np.round(np.concatenate([zlow, zs]), 4)), face(0.), front)), thick=.06)
    rear = [(61.05, FLANK_END), (backy(FLANK_END), FLANK_END), (backy(24.64), 24.64), (61.05, top(61.05))]
    stone(s(grid([61.05, 63.4, 65.8, 68.2, 70.6, 73.0, 75.4, 77.4, 79.2], np.arange(FLANK_END, 25.2, .69), face(0.), rear)), thick=.06)
    # twenty-four boards like scales: each stands out at its front edge and dies away to the back, with a slit of shade between
    ys = np.linspace(5.66, 61.05, 25)
    for i, (a, b) in enumerate(zip(ys[:-1], ys[1:])):
        a1, b1 = a + .055, b; za, zb = (max(low(y), FLOOR + .02) if y < UNDER_END + 1 else (1.75 if y < 50 else FLANK_END) for y in (a1, b1)); ta, tb = top(a1) - .01, top(b1) - .01; o, o2 = -.30, -.035; tone = shades(CREAM*[1.0, 1.0, 1.01], 1, .022)[0]
        P = lambda y, z, t: np.array(at(y, z, t)); rows = np.linspace(0, 1, 15)
        for r0, r1 in zip(rows[:-1], rows[1:]):
            q = lambda y, r, t: P(y, za + (ta - za)*r, t) if y == a1 else P(y, zb + (tb - zb)*r, t)
            tone2 = tone*(1 + R().normal(0, .012))
            plates(s([np.array([q(a1, r0, o), q(b1, r0, o2), q(b1, r1, o2), q(a1, r1, o)])]), tone2, gap=.003, bevel=0, thick=.008)
            plates(s([np.array([q(a1, r0, .05), q(a1, r0, o), q(a1, r1, o), q(a1, r1, .05)])]), tone2*[1.05, 1.0, .95], gap=0, bevel=0, thick=.01)
        plates(s([np.array([P(a1, za, -.002), P(b1, zb, -.002), P(b1, zb, o2 + .004), P(a1, za, o + .004)])]), tone*.9, gap=0, bevel=0, thick=.01)      # its underside
        body([(a1 + .004, za + .004), (b1 - .001, zb + .004), (b1 - .001, tb), (a1 + .004, ta)], lambda y, z, t: (k*(half(y) - (.06*(1 - t) + t*((o + .006) + (o2 - o - .003)*(y - a1)/(b1 - a1)))), y, z), 0, 1, CORE*.9)
        if i % 3 == 1: beam(np.array(at(a + .025, low(a, .5) if a < 31 else 4.5, .035)), np.array(at(a + .025, top(a) - .5, .035)), .02, .02, (.9, .86, .74), up=(0, 1, 0))     # a strip lamp in the slit
    # the front end, the inner face over the entrance, the sloping underside
    u0, u1 = sorted((k*W, k*(W - WALL))); f = [np.array([(u0, 0, a), (u1, 0, a), (u1, 0, b), (u0, 0, b)]) for a, b in zip(zs[:-2], zs[1:-1])]
    stone(f, thick=.06)
    inner = [(0, low(0)), (7.2, low(7.2)), (7.2, 17.1), (0, 17.1)]
    stone([q[::-1] for q in s(grid([0, 2.4, 4.8, 7.2], np.unique(np.round(np.concatenate([zlow, zs]), 4)), face(WALL), inner))], CREAM*.99, thick=.06)
    us = np.concatenate([lines(0, 5.62, 1.4), [7.2], lines(7.2, UNDER_END, 1.35)[1:]]); t0 = lambda a: .062 if a < 5.6 else 0.; t1 = lambda a: WALL - (.062 if a < 7.1 else 0.)          # beside the feet of the upright plates, not under them
    stone(s([np.array([at(a, low(a), t1(a)), at(b, low(b), t1(a)), at(b, low(b), t0(a)), at(a, low(a), t0(a))]) for a, b in zip(us[:-1], us[1:])]), CREAM*.98, thick=.06)
    us = lines(50, backy(FLANK_END) - .05, 1.6); stone(s([np.array([at(a, FLANK_END - .042, 1.36 if a > 77 else WALL), at(b, FLANK_END - .042, 1.36 if a > 77 else WALL), at(b, FLANK_END - .042, .018), at(a, FLANK_END - .042, .018)]) for a, b in zip(us[:-1], us[1:])]), CREAM*.95, thick=.06)
    # the slope at the back: the outermost rib, wider than the others
    L = (ZK - FLANK_END)/np.sin(LEAN); ss = lines(0, L, 1.24); wide = 1.36
    slope = lambda a, t: (k*(half(YK + a*DOWN[0]) - t), YK + a*DOWN[0], ZK + a*DOWN[1])
    stone([q if k > 0 else q[::-1] for q in [np.array([slope(b, wide), slope(b, 0), slope(a, 0), slope(a, wide)])[::-1] for a, b in zip(ss[:-1], ss[1:])]], thick=.06)
    cut = lambda a, d: a if a < L - .01 else a - d*LEVEL
    inn = lambda a, d: np.array(slope(cut(a, d), wide)) - np.array([0, OUT[0], OUT[1]])*d
    stone([q if k < 0 else q[::-1] for q in [np.array([inn(b, .75), inn(b, 0), inn(a, 0), inn(a, .75)])[::1] for a, b in zip(ss[:-1], ss[1:])]], CREAM*.96, thick=.05)
    body([(0.045, -.012), (L - .012 - .012*LEVEL, -.012), (L - .012 - 1.2*LEVEL, -1.2), (0.045, -1.2)], lambda a, d, t: tuple(np.array(slope(a, t)) + np.array([0, OUT[0], OUT[1]])*d), .012, wide - .012, CORE)
    boxes([inn(L - .35, -.004) - np.array([k*-.65, 0, .0])], (.55, .05, .05), BLACK, 'HeroMetal', 0)
    # white metal along the top
    for a, b in ((-.05, 20.), (20., 41.), (41., YK + .02)):
        for p in (0,): cx = lambda y: np.array([k*(half(y) - WALL/2 + .02), y, top(y) + .035]); beam(cx(a), cx(b), WALL + .16, .09, WHITE)


# ---------------------------------------------------------------------------------------------------------------- the front
def frame():
    w = W - WALL; xs = np.linspace(-w, w, 46); zs = np.linspace(FASCIA, TOP - .05, 5); P = lambda a, b: (a, .07, b)
    stone(grid(xs, zs, P), thick=.05)
    stone([np.array([(a, .55, FASCIA), (b, .55, FASCIA), (b, .07, FASCIA), (a, .07, FASCIA)])[::-1][[1, 0, 3, 2]] for a, b in zip(xs[:-1], xs[1:])], CREAM*.97, thick=.05)
    box(-w - .3, w + .3, .10, .52, FASCIA + .03, TOP - .06, CORE, bevel=0); box(-w - .3, w + .3, .3, .95, FASCIA + .30, TOP - .06, CORE*1.5, bevel=0)
    box(-w - .02, w + .02, .02, 1.0, TOP - .055, TOP + .02, WHITE, 'HeroMetal')
    # the white ceiling between the frame and the red fields
    ys = [.5, 1.6, 2.8, 4.0]; Q = []
    for a, b in zip(xs[:-1], xs[1:]):
        for y0, y1 in zip(ys[:-1], ys[1:]): Q.append(np.array([(a, y0, SOFFIT), (a, y1, SOFFIT), (b, y1, SOFFIT), (b, y0, SOFFIT)]))
    plates(Q, shades(WHITE*.97, len(Q), .01), gap=.004, bevel=0, thick=.03); box(-w - .2, w + .2, .45, 7.6, SOFFIT + .02, SOFFIT + .35, WHITE*.5, bevel=0)
    for i in range(1, 15):          # small round lamps over the fins
        x = fin_x(i); m.turned(x, -(.75 + c.ORIGIN[1] + arc(x)*.55), [(0, SOFFIT - .03), (.09, SOFFIT - .03), (.11, SOFFIT + .01)], 12, False, 'HeroMetal', (.85, .82, .74))


def fins():
    zs = np.concatenate([[FLOOR, 2.42], np.linspace(2.42, 16.93, 22)[1:]]); h = FIN/2
    for i in range(1, 15):
        x, e = fin_x(i), arc(fin_x(i)); f = lambda z: fin_front(z) + e; r = lambda z: behind(z) + e + .02
        Q = [np.array([(x - h, f(a), a), (x + h, f(a), a), (x + h, f(b), b), (x - h, f(b), b)]) for a, b in zip(zs[:-1], zs[1:])]; stone(Q[:2], thick=.035, gap=.002, bevel=0); stone(Q[2:], thick=.035)
        for s in (-1, 1):
            Q = []
            for a, b in zip(zs[:-1], zs[1:]):
                n = 3 if 10.2 < b < 13 else 1          # where the red field curls in, the plates follow it
                zz = np.linspace(a, b, n + 1); q = [(x + s*h, f(a), a), (x + s*h, r(a), a), *[(x + s*h, r(z), z) for z in zz[1:-1]], (x + s*h, r(b), b), (x + s*h, f(b), b)]
                Q.append(np.array(q if s > 0 else q[::-1]))
            stone(Q, thick=.035)
        zz = np.unique(np.concatenate([np.linspace(FLOOR - .3, 16.95, 44), [2.40, 2.42, 2.44]])); line = [(float(np.interp(z, zs, [f(q) for q in zs])) + (.012 if abs(z - 2.42) < .03 else .03), z) for z in zz] + [(e + 5.0, zz[-1]), (e + 5.0, zz[0])]; body(line, lambda a, b, t: (t, a, b), x - h + .028, x + h - .028, CORE)
        y = float(f(16.7)); box(x - h - .01, x + h + .01, y - .14, y + .1, 16.70, SOFFIT + .01, CREAM*.98, bevel=.006)


def bays():
    """(left x, right x, their shift on the arc) of the fifteen fields between the fins."""
    h = FIN/2; out = []; edge = half(5.) - WALL
    X = [-edge - .25] + [fin_x(i) for i in range(1, 15)] + [edge + .25]
    for j in range(15): a, b = X[j] + (h if j else 0), X[j + 1] - (h if j < 14 else 0); out.append((a, b, arc(a), arc(b)))
    return out


def fields():
    """The red fields: clay strips that hang down and curl in to the glass."""
    n = 30; t = np.linspace(0, 1, n); z = panel_z(t); y = panel_y(z); run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(z)))])
    for a, b, ea, eb in bays():
        us = np.linspace(0, 1, 5); P = np.stack([np.stack([a - .03 + (b - a + .06)*us, y[i] + ea + (eb - ea)*us, np.full(5, z[i])], 1) for i in range(n)]); o = R().random(2)*4
        uv = np.stack([P[..., 0]/1.15 + o[0], np.repeat(-run[:, None], 5, 1)/1.15 + o[1]], 2); tone = RED*(1 + .05*R().normal(size=(n, 5, 1))); sheet(P, tone.reshape(-1, 3), 'HeroClay', uv, (0, -1, -.3))
        q = [(float(yy) + .02, zz) for yy, zz in zip(y, z)]; q = [*q, (4.6, 10.57), (4.6, 17.0), (1.46, 17.0)]
        body(q, lambda u, v, s: (a + (b - a)*s, u + ea + (eb - ea)*s, v), -.12, 1.12, RED*.3)


HALL = lambda P: np.stack([np.clip((P[..., 0] + 27)/54, .002, .998), np.clip((P[..., 2] - FLOOR)/(10.56 - FLOOR), .004, .996)], -1)
def glazing():
    for j, (a, b, ea, eb) in enumerate(bays()):
        if j == 0: a, ea = -CORNER_X, arc(CORNER_X)
        if j == 14: b, eb = CORNER_X, arc(CORNER_X)
        F = lambda u, v, d=0.: ((a + (b - a)*u), GLASS + ea + (eb - ea)*u + d, v); cut = [0, 1]
        if j == 0: cut = [0, .55/(b - a), 1]
        if j == 14: cut = [0, 1 - .55/(b - a), 1]
        for u0, u1 in zip(cut[:-1], cut[1:]):
            Q = [np.array([F(u0, v0), F(u1, v0), F(u1, v1), F(u0, v1)]) for v0, v1 in zip(ROWS[:-1], ROWS[1:])]; plates(Q, (1., 1., 1.), 'HeroHall', gap=.03, bevel=0, thick=.05, uv=HALL, tilt=.0025)
        for v in ROWS[1:-1]: beam(F(0, v, -.02), F(1, v, -.02), .09, .055, BLACK)
        for v in (ROWS[0] + .03, ROWS[-1] - .02): beam(F(0, v, -.01), F(1, v, -.01), .10, .07, FRAME*.8)
        for u, s in ((0, 1), (1, -1)):
            if (j, u) in ((0, 0), (14, 1)): continue
            p = np.array(F(u, 0, -.03)); beam(p*[1, 1, 0] + [s*.03, 0, FLOOR], p*[1, 1, 0] + [s*.03, 0, 10.56], .06, .08, FRAME, up=(0, 1, 0))
        if j in (0, 14): p = np.array(F(cut[1], 0, -.05)); beam(p*[1, 1, 0] + [0, 0, FLOOR], p*[1, 1, 0] + [0, 0, 10.5], .11, .12, FRAME, up=(0, 1, 0))
        body([(0, FLOOR - .2), (1, FLOOR - .2), (1, 10.7), (0, 10.7)], lambda u, v, t: (a - .1 + (b - a + .2)*u, GLASS + ea + (eb - ea)*u + .03 + t, v), 0, .35, BLACK, 'HeroMetal')


def foyer_side(k):
    """The glass under the sloping side walls."""
    d = .72; y0 = GLASS + float(arc(CORNER_X)); ys = np.concatenate([[y0], lines(y0 + .55, UNDER_END - 1.2, 1.32)]); at = lambda a, b, t=0.: (k*(half(a) - d - t), a, b); lim = [(y0, FLOOR), (UNDER_END - .6, FLOOR), (y0, under(y0) + .02)]
    uv = lambda P: np.stack([np.clip((P[..., 1] - 5)/34, .01, .99), np.clip((P[..., 2] - FLOOR)/(10.56 - FLOOR), .004, .996)], -1)
    Q = grid(ys, ROWS, at, lim); plates(Q if k < 0 else [q[::-1] for q in Q], (1., 1., 1.), 'HeroHall', gap=.05, bevel=0, thick=.05, uv=uv, tilt=.002)
    for y in ys[1:]:
        t = under(y) + .02
        if t > FLOOR + .15: beam(at(y, FLOOR, -.03), at(y, t, -.03), .085, .13, FRAME, up=(k, 0, 0))
    for v in ROWS[1:-1]:
        e = (PIER - v)/(PIER - FLOOR)*UNDER_END
        if e > y0 + .3: beam(at(y0, v, -.02), at(e, v, -.02), .07, .06, FRAME*.9)
    body([(y0 + .02, FLOOR - .2), (UNDER_END + .4, FLOOR - .2), (UNDER_END + .4, under(UNDER_END)), (y0 + .02, under(y0) + .3)], lambda a, b, t: at(a, b, .035 + t), 0, .35, BLACK, 'HeroMetal')
    p = np.array(at(y0, 0, -.0)); beam(p*[1, 1, 0] + [0, .01, FLOOR], p*[1, 1, 0] + [0, .01, under(y0)], .07, .07, FRAME*[.9, 1, 1.05], up=(0, 1, 0))


# ---------------------------------------------------------------------------------------------------------------- the seven doors
def canopies():
    low = [(-.66, 5.66), (-.55, 5.45), (-.40, 5.22), (-.17, 4.96), (.16, 4.72), (.56, 4.60), (1.1, 4.57), (2.4, 4.57), (4.5, 4.58)]; p = np.array(low); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); q = np.linspace(0, s[-1], 40)
    from finestone import smooth
    p = np.stack([smooth(list(zip(s, p[:, i])))(q) for i in (0, 1)], 1); t = unit(np.gradient(p, axis=0)); up = np.stack([-t[:, 1], t[:, 0]], 1); up = np.where(up[:, 1:] < 0, -up, up); hi = p + up*np.interp(np.linspace(0, s[-1], 40), [0, 1.3], [.13, .42])[:, None]; wide = 1.29
    for j in range(7):
        x = PITCH*(j - 3); e = float(arc(x)); mv = lambda a: [(u + e, v) for u, v in a]
        body(mv(p) + mv(hi)[::-1], lambda a, b, u: (x + u, a, b), -wide, wide, FRAME*1.02, 'HeroMetal')
        ins = lambda a, b, lo, hi_, off: np.stack([np.stack([np.full(len(a), x + u), a[:, 0] + e + b[:, 0]*off, a[:, 1] + b[:, 1]*off], 1) for u in np.linspace(lo, hi_, 3)], 1)
        k = slice(2, -1); A = ins(p[k], up[k], -wide + .08, wide - .08, -.012); sheet(A, AQUA*(1 + .02*R().normal()), 'HeroCanopy', np.zeros((A.shape[0], 3, 2)), (0, -.6, -.8)); B = ins(hi[k], up[k], -wide + .08, wide - .08, .012); sheet(B, AQUA*1.15, 'HeroCanopy', np.zeros((B.shape[0], 3, 2)), (0, .3, 1))
        for q_, sg in ((A, -1), (B, 1)):          # the thin edge of the glass
            for col in (0, 2): beam(q_[0, col], q_[1, col], .01, .01, AQUA*.6)
        for sd in (-1, 1):
            i0, i1 = p[k] + up[k]*.045, hi[k] - up[k]*.045; S = np.stack([np.stack([np.full(len(i0), x + sd*(wide + .012)), i0[:, 0] + e, i0[:, 1]], 1), np.stack([np.full(len(i1), x + sd*(wide + .012)), i1[:, 0] + e, i1[:, 1]], 1)], 1); sheet(S, AQUA*1.05, 'HeroCanopy', np.zeros((S.shape[0], 2, 2)), (sd, 0, 0))
        if j in (0, 1, 5, 6): door(x, e)


def door(x, e):
    """A porch of dark green glass with two leaves."""
    h, y0, y1, z1 = 1.20, e - .02, e + 3.2, 4.58; dark = lambda n: shades(GLASSY, n, .12)
    X = [-h + .05, -.86, 0, .86, h - .05]; Q = [np.array([(x + a, y0, FLOOR + .02), (x + b, y0, FLOOR + .02), (x + b, y0, z1), (x + a, y0, z1)]) for a, b in zip(X[:-1], X[1:])]; plates(Q, shades((.14, .22, .18), 4, .15), 'HeroHall', gap=.012, bevel=0, thick=.02, tilt=.002, uv=HALL)
    for s in (-1, 1): q = np.array([(x + s*h, y0 + .06, FLOOR), (x + s*h, y1, FLOOR), (x + s*h, y1, z1), (x + s*h, y0 + .06, z1)]); plates([q if s > 0 else q[::-1]], dark(1), 'HeroGlass', gap=0, bevel=0, thick=.02)
    box(x - h + .03, x + h - .03, y0 + .012, y1, FLOOR, z1 - .01, BLACK, 'HeroMetal', 0)
    for s in (-1, 1): box(x + s*h - .055, x + s*h + .055, y0 - .05, y0 + .07, FLOOR, z1 + .02, FRAME, 'HeroMetal', .004)
    box(x - h, x + h, y0 - .03, y0 + .03, FLOOR, FLOOR + .05, FRAME*.7, 'HeroMetal', 0); box(x - .86, x + .86, y0 - .03, y0 + .01, 4.12, 4.16, FRAME*.8, 'HeroMetal', 0)
    for u in (-.13, .13):
        beam((x + u, y0 - .09, 2.65), (x + u, y0 - .09, 4.0), .035, .035, STEEL, up=(0, 1, 0))
        for z in (2.8, 3.85): beam((x + u, y0 - .09, z), (x + u, y0, z), .02, .02, STEEL)
    for u in (-.60, .60):                                                       # posters of the concerts, invented: a coloured sheet, a spot, two strips instead of writing
        r = R(); a, b = r.uniform(.03, .45, 3), r.uniform(.1, .7, 3); box(x + u - .20, x + u + .20, y0 - .022, y0, 2.72, 3.52, a, 'HeroMetal', 0); box(x + u - .12, x + u + .12, y0 - .026, y0 - .01, 3.02, 3.36, b, 'HeroMetal', 0)
        for z in (2.80, 2.89): box(x + u - .15, x + u + .15, y0 - .026, y0 - .01, z, z + .045, (.75, .74, .70), 'HeroMetal', 0)
    for u in (-.62, .62): box(x + u - .11, x + u + .11, y0 - .02, y0 + .0, 4.24, 4.36, (.8, .8, .76), 'HeroMetal', 0)


# ---------------------------------------------------------------------------------------------------------------- floor, stairs, side houses
STEP = 24
def stairs():
    xs = np.linspace(-STAIR_X, STAIR_X, STEP + 1); A = arc; deep = (STAIR_TOP - STAIR_FOOT)/TREADS
    for n in range(TREADS):
        z = RISE*(n + 1); y = STAIR_FOOT + deep*n; Q, T = [], []; bond = (xs[1] - xs[0])*.5*(n % 2); cx = np.unique(np.concatenate([[-STAIR_X], xs + bond, [STAIR_X]]).clip(-STAIR_X, STAIR_X))
        for a, b in zip(cx[:-1], cx[1:]):
            ea, eb = float(A(a)), float(A(b)); d = deep + .06 if n < TREADS - 1 else 1.1
            Q.append(np.array([(a, y + ea, z), (b, y + eb, z), (b, y + eb + d, z), (a, y + ea + d, z)])); T.append(np.array([(a, y + ea, z - RISE if n else -3), (b, y + eb, z - RISE if n else -3), (b, y + eb, z - .004), (a, y + ea, z - .004)]))
        plates(Q, shades(GREY*1.05, len(Q), .05), 'HeroStep', gap=.005, bevel=.006, thick=.03); plates(T, shades(GREY*.92, len(T), .05), 'HeroStep', gap=.005, bevel=.006, thick=.03)
        line = [(u, float(A(u)) + y + .012) for u in cx]; line = [(u*(1 - .0001*(n + 1)), v) for u, v in line]; body(line + [(line[-1][0], 6.5 - .01*n), (line[0][0], 6.5 - .01*n)], lambda a, b, t: (a, b, t), -3 if n == 0 else z - RISE - .02, z - (.012 if n < TREADS - 1 else .022), GREY*.45, 'HeroStep')
        for i in range(1, 15):          # a small lamp in each riser, in lines before the fins
            u = fin_x(i) - .9; box(u - .045, u + .045, float(A(u)) + y - .006, float(A(u)) + y + .01, z - .10, z - .05, (.16, .17, .20), 'HeroMetal', 0)


EDGE = [(-2.9, 31.35), (20, 31.0), (50, 30.6), (58, 29.4), (85, 28.2)]          # how wide the floor round the house is: (Y, x)
edge = lambda Y: np.interp(Y, [p[0] for p in EDGE], [p[1] for p in EDGE])
floor_z = lambda Y: np.interp(Y, [40, 58], [FLOOR, TERRACE])
def podium():
    # paving in front
    ys = np.array([STAIR_TOP + 1.0, -3.6, -2.0, -.6, .8, 2.2, 3.6, 5.0]); most = 7.6; xs = lines(-STAIR_X, STAIR_X, 1.23); Q = []
    for a, b in zip(xs[:-1], xs[1:]):
        for u, v in zip(ys[:-1], ys[1:]): ea, eb = float(arc(a)), float(arc(b)); Q.append(np.array([(a, u + ea, FLOOR), (b, u + eb, FLOOR), (b, min(v + eb, most), FLOOR), (a, min(v + ea, most), FLOOR)]))
    plates(Q, shades(PAVE, len(Q), .05), 'HeroStep', gap=.006, bevel=.004, thick=.03)
    for k in (-1, 1):
        s = lambda q: q if k > 0 else q[::-1]
        Q = []; ys = np.concatenate([lines(-2.9, most, 1.5), lines(most, 85, 1.5)[1:]])
        for a, b in zip(ys[:-1], ys[1:]):
            e0 = lambda y: STAIR_X + .01 if b < most + .01 else (half(y) - .8 if y < 74.3 else 0.)
            for i in range(9):
                p = lambda y, i: (k*(min(e0(y), 19.3) + (edge(y) - min(e0(y), 19.3))*i/9) if y > 40 else k*(e0(y) + (edge(y) - e0(y))*i/9), y, float(floor_z(y))); Q.append(np.array(s([p(a, i), p(a, i + 1), p(b, i + 1), p(b, i)])))
        plates(Q, shades(PAVE*.97, len(Q), .05), 'HeroStep', gap=.006, bevel=0, thick=.03)
        # its edge: a tall slab that leans out over a dark hollow, as a bench of shade along the pavement
        ys = lines(-2.6, 85, 2.1); up = lambda y: float(floor_z(y)) + .17; Q, B, C = [], [], []
        for a, b in zip(ys[:-1], ys[1:]):
            for z0, z1, d0, d1 in ((.92, None, .30, .0),): Q.append(np.array(s([(k*(edge(a) + d1), a, z0), (k*(edge(b) + d1), b, z0), (k*(edge(b) + d0 - .004), b, up(b) - .046), (k*(edge(a) + d0 - .004), a, up(a) - .046)])))
            B.append(np.array(s([(k*(edge(a) + .30), a, up(a)), (k*(edge(b) + .30), b, up(b)), (k*(edge(b) - .08), b, up(b)), (k*(edge(a) - .08), a, up(a))]))); C.append(np.array(s([(k*(edge(a) - .55), a, -3), (k*(edge(b) - .55), b, -3), (k*(edge(b) - .55), b, .95), (k*(edge(a) - .55), a, .95)])))
        plates(Q, shades(GREY*1.08, len(Q), .04), 'HeroStep', thick=.05); plates(B, shades(GREY*1.1, len(B), .04), 'HeroStep', thick=.05); plates(C, shades(GREY*.55, len(C), .06), 'HeroStep', thick=.05)
        for a, b in zip(ys[:-1], ys[1:]):
            body([(0, .925), (0, 0), (.262, 1), (-.10, 1)], lambda u, v, t: (k*(edge(a + (b - a)*t) + (u + .03 if v == 1 else (-.60 if v > .5 else -.03))), a + (b - a)*t, (up(a + (b - a)*t) - .006 if v == 1 else .935)), 0, .993 if b > 84.9 else 1, GREY*.4, 'HeroStep')
        # the slab beside the stairs
        q = [(-6.35, .28), (-2.9, 2.068), (-1.9, 2.068), (-1.9, -3), (-6.35, -3)]; body(q, lambda a, b, t: (k*t, a, b), STAIR_X, STAIR_X + 1.86, GREY*1.12, 'HeroStep')
        q = [(-6.9, .15), (-6.3, .15), (-6.3, -3), (-6.9, -3)]; body(q, lambda a, b, t: (k*t, a, b), STAIR_X - .3, STAIR_X + 2.2, GREY*.95, 'HeroStep')
    pts = [(-2.8, 30.7), (20, 30.35), (50, 29.95), (58, 28.75), (84.4, 27.55)]
    for (a, xa), (b, xb) in zip(pts[:-1], pts[1:]): body([(-1, a), (1, a), (1, b), (-1, b)], lambda u, y, t: (u*(xa + (xb - xa)*(y - a)/(b - a)), y, -3 if t == 0 else float(floor_z(y)) - .012), 0, 1, GREY*.4, 'HeroStep')


def fronted(k, x0, x1, y, z0, z1, base=BROWN, size=(1.15, .56)):
    """A wall of dark granite that looks to the square."""
    a, b = sorted((k*x0, k*x1)); Q = grid(lines(a, b, size[0]), lines(z0, z1, size[1]), lambda u, v: (u, y, v), bond=.5); plates(Q, shades(base, len(Q), .05, .015), 'HeroStep', gap=.007, bevel=.004, thick=.05); box(a + .012, b - .012, y + .012, y + .4, z0, z1 - .012, base*.4, 'HeroStep', 0)


def side_houses():
    """The low blocks against the side walls: stairs and offices. The right one is broad, the left one narrow and bowed."""
    Y, Z = UNDER_END, 12.0; slots = [1.95, 2.95, 3.45, 5.55, 6.10, 8.0, 8.55, 10.9, 11.9]
    for k, w_ in ((1, 1.05), (-1, 1.05)):
        a, b = half(Y) - .3, half(Y) + w_; A, B = sorted((k*a, k*b)); Q = [np.array([(A, Y + .35, u), (B, Y + .35, u), (B, Y + .35, v), (A, Y + .35, v)]) for u, v in zip(slots[:-1], slots[1:])]
        plates(Q, shades((.045, .055, .055), len(Q), .25), 'HeroGlass', gap=.04, bevel=0, thick=.04); box(A, B, Y + .38, Y + 1.0, FLOOR - .1, Z - .05, BLACK, 'HeroMetal', 0)
        for v in slots: box(A, B, Y + .29, Y + .37, v - .03, v + .03, FRAME, 'HeroMetal', 0)
        for u in (k*(b - .04), k*(half(Y) + .04)): box(u - .04, u + .04, Y + .27, Y + .37, FLOOR, Z - .05, FRAME, 'HeroMetal', 0)
        box(A, B + (0 if k > 0 else 0), Y - .0, Y + 1.2, Z - .06, Z + .06, BROWN*1.2, 'HeroStep', .01)
    # right: granite front and back, stone side with long grooves
    x0, x1 = half(Y) + 1.05, 29.75; fronted(1, x0, x1, Y, FLOOR - .1, Z); side = lambda y: x1 - .03*(y - Y)
    Q = grid(lines(Y + .4, Y, .4)[::-1], lines(FLOOR - .1, Z, .56), lambda u, v: (x1, u, v)); plates(Q, shades(BROWN, len(Q), .05, .015), 'HeroStep', thick=.05)
    box(x0, x1, Y - .01, Y + .5, Z - .02, Z + .07, BROWN*1.3, 'HeroStep', .01); box(x0 - .02, x0 + .3, Y + .02, Y + .6, FLOOR, Z - .03, BROWN*.6, 'HeroStep', 0)
    Q = grid(lines(Y + .4, 48.5, 1.6), [FLOOR - .1, 2.75, 3.6], lambda u, v: (side(u) - .12, u, v)); stone(Q, CREAM*.94, thick=.05); hi = 9.3
    zs = lines(3.62, hi, .235)
    for n, (u, v) in enumerate(zip(zs[:-1], zs[1:])):          # lying louvres of stone, each leaning over the next
        for a, b in zip(*(lambda q: (q[:-1], q[1:]))(lines(Y + .4, 48.5, 3.2))): plates([np.array([(side(a) - .10, a, u), (side(b) - .10, b, u), (side(b) - .02, b, v), (side(a) - .02, a, v)]), np.array([(side(a) - .22, a, v), (side(a) - .02, a, v), (side(b) - .02, b, v), (side(b) - .22, b, v)])], shades(CREAM*[.93, .88, .82], 1, .05)[0], gap=.006, bevel=0, thick=.05)
    body([(x0 - 1.6, Y + .4), (x1 - .28, Y + .4), (side(48.5) - .28, 48.4), (21.5, 48.4)], lambda a, b, t: (a, b, t), FLOOR - .2, hi - .05, CORE)
    box(x0 - 1.5, x1 - .15, Y + .45, 48.5, hi - .05, hi + .03, ZINC*.8, 'HeroRoof', 0); Q = grid(lines(23., 28.9, 1.2), lines(FLOOR - .1, 10.6, .56), lambda u, v: (u, 49.0, v)); plates([q[::-1] for q in Q], shades(BROWN, len(Q), .05, .015), 'HeroStep', thick=.05); box(22.3, 28.888, 48.35, 48.988, FLOOR - .1, 10.588, BROWN*.4, 'HeroStep', 0)
    box(28.8, side(48.5) + .01, 48.44, 48.62, FLOOR - .2, hi + .04, CREAM*.94, bevel=.008)          # closes the ends of the louvres
    plates([np.array([(27.9, 49.03, 7.0), (25.0, 49.03, 7.0), (25.0, 49.03, 8.5), (27.9, 49.03, 8.5)])], (.03, .035, .035), 'HeroGlass', gap=0, bevel=0, thick=.06); box(26.4, 26.5, 49.0, 49.07, 7.0, 8.5, FRAME*.6, 'HeroMetal', 0)
    # left: a bowed wall of the same granite, a roof terrace behind its edge
    x2 = half(Y) + 2.25; fronted(-1, half(Y) + 1.05, x2, Y, FLOOR - .1, Z); t = np.linspace(0, 1, 15); wy = Y + 18.4*t; wx = half(wy) + 2.25 + 1.0*t + .75*np.sin(t*pi); zs = lines(FLOOR - .1, Z, .56); Q = []
    for i in range(14):
        for u, v in zip(zs[:-1], zs[1:]):
            if 9 <= i <= 11 and 2.6 < (u + v)/2 < 5.1 + (11 - i)*.55 - .55: continue
            Q.append(np.array([(-wx[i], wy[i], u), (-wx[i + 1], wy[i + 1], u), (-wx[i + 1], wy[i + 1], v), (-wx[i], wy[i], v)])[::-1])
    plates(Q, shades(BROWN*1.12, len(Q), .05, .015), 'HeroStep', gap=.007, bevel=.004, thick=.05); wb = np.clip(wy, Y + .02, wy[-1] - .02); inner = [(-(x - .32), y) for x, y in zip(wx, wb)]
    body([(-(x - .045), y) for x, y in zip(wx, wb)] + inner[::-1], lambda a, b, s: (a, b, s), 6.6, Z - .02, BROWN*.4, 'HeroStep'); body([(-(x - .045), y) for x, y in zip(wx[:10], wb[:10])] + inner[:10][::-1], lambda a, b, s: (a, b, s), FLOOR - .2, 6.6, BROWN*.4, 'HeroStep'); body([(-(x - .045), y) for x, y in zip(wx[12:], wb[12:])] + inner[12:][::-1], lambda a, b, s: (a, b, s), FLOOR - .2, 6.6, BROWN*.4, 'HeroStep')
    body(inner + [(-21.9, wy[-1] - .05), (-24.3, Y + .4)], lambda a, b, s: (a, b, s), FLOOR - .2, Z - 1.1, (.03, .03, .03), 'HeroStep'); we = wy + np.where(np.arange(15) == 0, -.02, np.where(np.arange(15) == 14, .02, 0)); body([(-(x + .03), y) for x, y in zip(wx, we)] + [(-(x - .36), y) for x, y in zip(wx, we)][::-1], lambda a, b, s: (a, b, s), Z - .03, Z + .06, BROWN*1.4, 'HeroStep')
    Q = grid(lines(-wx[-1], -22.1, 1.2), zs, lambda u, v: (u, wy[-1], v)); plates([q[::-1] for q in Q], shades(BROWN*1.12, len(Q), .05, .015), 'HeroStep', thick=.05); box(-wx[-1] + .012, -21.9, wy[-1] - .4, wy[-1] - .012, FLOOR - .1, Z - .012, BROWN*.4, 'HeroStep', 0)
    g = [np.array([(-(wx[i] - .28), wy[i], 2.55), (-(wx[i + 1] - .28), wy[i + 1], 2.55), (-(wx[i + 1] - .28), wy[i + 1], 6.6), (-(wx[i] - .28), wy[i], 6.6)])[::-1] for i in (9, 10, 11)]; plates(g, shades((.03, .036, .036), 3, .2), 'HeroGlass', gap=.05, bevel=0, thick=.06)


# ---------------------------------------------------------------------------------------------------------------- the leaning back
def back():
    s = lambda z: (ZK - z)/np.sin(LEAN); O = np.array([0, *OUT]); P = lambda x, a, d=0.: np.array([x, YK + a*DOWN[0], ZK + a*DOWN[1]]) + O*d; end = s(RIB_END)
    inside = lambda a: half(YK + a*DOWN[0]) - 1.36                                   # inner edge of the outermost ribs
    cut = lambda a, d: a if a < end - .01 else a + d*LEVEL
    ribs = [-x for x in RIB_X[::-1]] + list(RIB_X); sink = -.50                      # the fields lie this far behind the ribs
    for x in ribs:
        ss = lines(-.02, end, 1.24); h = RIB/2
        stone([np.array([P(x + h, a), P(x - h, a), P(x - h, b), P(x + h, b)])[::-1] for a, b in zip(ss[:-1], ss[1:])], thick=.04)
        for sg in (-1, 1): q = [np.array([P(x + sg*h, a, sink - .1), P(x + sg*h, a), P(x + sg*h, b), P(x + sg*h, cut(b, sink - .1), sink - .1)]) for a, b in zip(ss[:-1], ss[1:])]; stone(q if sg < 0 else [r[::-1] for r in q], CREAM*.97, thick=.04)
        body([(-.01, -.012), (end - .012 - .012*LEVEL, -.012), (end - .012 - 1.1*LEVEL, -1.1), (-.01, -1.1)], lambda a, d, t: tuple(P(t, a, d)), x - h + .012, x + h - .012, CORE); low = end + .036; q = [P(x - h, low - .7*LEVEL, -.7), P(x + h, low - .7*LEVEL, -.7), P(x + h, low - .034*LEVEL, -.034), P(x - h, low - .034*LEVEL, -.034)]; stone([np.array(q)[::-1]], CREAM*.95, thick=.02)
        q = P(x, end - .30, .004); boxes([q], (.5, .05, .05), BLACK, 'HeroMetal', 0); q = P(x, -.03, -.25); boxes([q + [0, -.12, .02]], (RIB + .06, .95, .07), CREAM*1.05, bevel=.005)
    for j in range(7):
        L = (lambda a: -inside(a)) if j == 0 else (lambda a, v=ribs[j - 1] + RIB/2: v); Rr = inside if j == 6 else (lambda a, v=ribs[j] - RIB/2: v); X = lambda a, u: L(a) + (Rr(a) - L(a))*u; big = lambda a: 2 if j in (0, 6) else 0
        S = [(s(a), s(b)) for a, b in BANDS]; F = lambda u, a, d: P(X(a, u), a, d); face = lambda u0, u1, a, b, d: np.array([F(u1, b, d), F(u0, b, d), F(u0, a, d), F(u1, a, d)])          # outward is up and to the back
        # stone between the windows
        for (a, b) in [(p[1], q[0]) for p, q in zip(S[:-1], S[1:])] + [(S[-1][1], s(5.30))]:
            Q = [face(u0, u1, a, b, sink) for u0, u1 in zip(np.linspace(0, 1, 4)[:-1], np.linspace(0, 1, 4)[1:])]; plates(Q, shades(PINK*(1. if b < s(7.6) else .95), len(Q), .03), 'HeroClay', gap=.004, bevel=0, thick=.05, tile=2.9, shift=True)
            for a0, d in ((a, 0), (b, 0)): plates([np.array([F(1, a0, sink - .012), F(0, a0, sink - .012), F(0, a0, sink - .75), F(1, a0, sink - .75)])[::(1 if a0 == a else -1)]], CREAM*.9, gap=0, bevel=0, thick=.02)
            body([(a + .02, sink - .02), (b - .02, sink - .02), (b - .02, sink - .9), (a + .02, sink - .9)], lambda v, d, t: tuple(F(t, v, d)), -.03, 1.03, CORE)
        n = 5; foot = end + (sink + .04)*LEVEL; Q = [face(u0, u1, s(5.30), foot, sink + .04) for u0, u1 in zip(np.linspace(0, 1, n)[:-1], np.linspace(0, 1, n)[1:])]; stone(Q, CREAM*[1.0, .96, .92], thick=.05, gap=.012); body([(s(5.30), sink), (foot - .012, sink), (end - .012 + (sink - .7)*LEVEL, sink - .7), (s(5.30) - .4, sink - .7), (s(5.30) - .4, sink - .1)], lambda v, d, t: tuple(F(t, v, d)), -.03, 1.03, CORE)
        plates([face(0, 1, -.0, s(24.2) + .02, sink)], WHITE*.9, 'HeroMetal', gap=0, bevel=0, thick=.05)
        # windows behind lying slats
        for r, (a, b) in enumerate(S):
            cols = 4; U = np.linspace(0, 1, cols + 1); Q = [face(u0, u1, a, b, sink - .62) for u0, u1 in zip(U[:-1], U[1:])]; cell = R().integers(0, 32, cols)
            for q, g in zip(Q, cell):
                f = q.mean(0); du, dv = q[0] - q[1], q[2] - q[1]; lu, lv = np.linalg.norm(du), np.linalg.norm(dv); uv = lambda p: np.stack([(g % 8 + np.clip(((p - q[1])@du)/lu**2, .01, .99))/8, (g//8 + np.clip(((p - q[1])@dv)/lv**2, .01, .99)*.98 + .01)/4], -1)
                plates([q], (.45, .47, .5), 'HeroPane', gap=.07, bevel=0, thick=.05, uv=uv, tilt=.002)
            plates([face(0, 1, a - .1, b + .1, sink - .66)], BLACK*1.2, 'HeroMetal', gap=0, bevel=0, thick=.1)
            k = 12 if r == 0 else 7; v = a + (np.arange(k) + .5)*(b - a)/k; lie = np.array([0, 1., 0])
            for q in v: beam(F(0.0, q, sink - .06), F(1.0, q, sink + .02), .10, .075, shades(CREAM*[1.12, 1.12, 1.13], 1, .03)[0], up=(0, -.10, 1))
            for u in (.02, .42, .47, .98): beam(F(u, a, sink - .16), F(u, b, sink - .16), .045, .06, WHITE*.7, up=O)
    body([(-.02, -1.1), (end - .06 - 1.1*LEVEL, -1.1), (end - .06 - 3.4*LEVEL, -3.4), (-.02, -3.4)], lambda a, d, t: tuple(P(t*(inside(a) + .3), a, d)), -1, 1, CORE)
    # its underside
    y1 = YK + end*DOWN[0] - .66; Q = grid(lines(-18.2, 18.2, 1.3), lines(73.6, y1, 1.35), lambda u, v: (u, v, RIB_END + .02)); plates([q[::-1] for q in Q], shades(WHITE*.92, len(Q), .02), gap=.006, bevel=0, thick=.03); body([(-18.4, 73.4), (18.4, 73.4), (18.0, y1 - .012), (-18.0, y1 - .012)], lambda a, b, t: (a, b, t), RIB_END + .04, RIB_END + .5, CORE)


def ground_floor():
    """The glass floor under the leaning back, its terrace, the doors for the artists."""
    Y0 = 74.; z0, z1 = TERRACE, RIB_END + .03; e = 18.55; piers = [-e] + [-x for x in RIB_X[::-1]] + list(RIB_X) + [e]
    for x in piers: q = grid([x + .46, x - .46], lines(z0, z1, .76), lambda u, v: (u, Y0 + .06, v)); stone(q, CREAM*.96, thick=.04); box(x - .44, x + .44, Y0 - .5, Y0 + .03, z0, z1, CORE, bevel=0); [stone([np.array([(x + s*.46, Y0 - .3, z0), (x + s*.46, Y0 + .06, z0), (x + s*.46, Y0 + .06, z1), (x + s*.46, Y0 - .3, z1)])[::s]], CREAM*.94, thick=.02) for s in (-1, 1)]
    def glass(x0, x1, y, at, cols, door=None):
        us = np.linspace(x0, x1, cols + 1); vs = [z0 + .08, 3.72, z1 - .05]; Q = []
        for a, b in zip(us[:-1], us[1:]):
            for u, v in zip(vs[:-1], vs[1:]): Q.append(np.array([at(b, u), at(a, u), at(a, v), at(b, v)]))
        plates(Q, shades((.030, .040, .052), len(Q), .2), 'HeroGlass', gap=.05, bevel=0, thick=.05, tilt=.002)
        for u in us: beam(at(u, z0), at(u, z1), .055, .09, FRAME*.8, up=(0, 1, 0))
        for v in vs: beam(at(x0, v), at(x1, v), .09, .055, FRAME*.8)
    for j, (a, b) in enumerate(zip(piers[:-1], piers[1:])):
        a, b = a + .46, b - .46
        if j != 3: glass(a, b, Y0, lambda u, v: (u, Y0 - .15, v), 2 if j in (0, 1, 5, 6) else 3)
        if j in (2, 4): x = (a + b)/2; doorway(x, Y0 - .10, z0)
        if j == 3:
            glass(a, b, Y0 - 1.2, lambda u, v: (u, Y0 - 1.2, v), 4); doorway(-.75, Y0 - 1.14, z0); doorway(.75, Y0 - 1.14, z0)
            for s, x in ((1, a), (-1, b)): stone([np.array([(x, Y0 - .3, z0), (x, Y0 - 1.3, z0), (x, Y0 - 1.3, z1), (x, Y0 - .3, z1)])[::-s]], CREAM*.9, thick=.02)
            box(a - .3, b + .3, Y0 - 1.3, Y0 + .1, z1 - .02, z1 + .2, CORE, bevel=0)
    box(-e, e, Y0 - 1.7, Y0 - 1.24, z0 - .1, z1 + .1, BLACK, 'HeroMetal', 0); [box(s*2.4 if s > 0 else -e, e if s > 0 else -2.4, Y0 - .6, Y0 - .19, z0 - .1, z1 + .1, BLACK, 'HeroMetal', 0) for s in (-1, 1)]
    for k in (-1, 1):          # the sides under the walls
        d = .95; at = lambda a, v, t=0.: (k*(half(a) - d - t), a, v); ys = lines(50.6, Y0, 5.2)
        for a in ys: p = at(a, 0); q = np.array([(p[0] + k*.05, a - .45, z0), (p[0] + k*.05, a + .45, z0), (p[0] + k*.05, a + .45, FLANK_END + .05), (p[0] + k*.05, a - .45, FLANK_END + .05)]); stone([q if k > 0 else q[::-1]], CREAM*.95, thick=.04); box(*sorted((p[0] + k*.036, p[0] - k*.5)), a - .438, a + .438, z0, FLANK_END + .05, CORE, bevel=0)
        for a, b in zip(ys[:-1], ys[1:]):
            us = np.linspace(a + .45, b - .45, 3); Q = [np.array([at(u, z0 + .06, .1), at(v, z0 + .06, .1), at(v, FLANK_END + .05, .1), at(u, FLANK_END + .05, .1)])[::k] for u, v in zip(us[:-1], us[1:])]; plates(Q, shades((.030, .040, .052), 2, .2), 'HeroGlass', gap=.05, bevel=0, thick=.05)
            for u in us: beam(at(u, z0, .08), at(u, FLANK_END + .04, .08), .055, .09, FRAME*.8, up=(k, 0, 0))
        body([(50.2, z0 - .1), (Y0 - .3, z0 - .1), (Y0 - .3, FLANK_END + .2), (50.2, FLANK_END + .2)], lambda a, b, t: at(a, b, .14 + t), 0, .5, BLACK, 'HeroMetal')
    # glass roof over the doors
    box(-6.7, 6.7, Y0 + .1, Y0 + 7.9, 3.93, 3.965, (.30, .36, .35), 'HeroCanopy', 0)
    for y in (Y0 + .6, Y0 + 4., Y0 + 7.4): box(-6.6, 6.6, y - .06, y + .06, 3.80, 3.925, STEEL*1.1, 'HeroMetal', .004)
    for x in np.linspace(-6.5, 6.5, 8): box(x - .035, x + .035, Y0 + .1, Y0 + 7.8, 3.86, 3.925, STEEL*1.1, 'HeroMetal', 0)
    for x in (-5.4, -2.7, 2.7, 5.4): q = [(x - .34, Y0 + 6.6), (x + .34, Y0 + 6.6), (x + .34, Y0 + 7.2), (x - .34, Y0 + 7.2)]; box(x - .32, x + .32, Y0 + 6.62, Y0 + 7.18, z0, 3.81, CREAM*.95, bevel=.01); box(x - .40, x + .40, Y0 + 6.54, Y0 + 7.26, z0, z0 + .12, GREY, 'HeroStep', .008)
    # edge of the terrace: slabs that lean out, a rail between them, broad steps in the middle
    e = 28.2; edge_y = 85.; xs = [2.7, 8.1, 13.5, 18.9, 24.3]
    for k in (-1, 1):
        for x in xs: x = k*x; body([(edge_y - .5, z0 + .5), (edge_y + .15, z0 + .5), (edge_y + 1.1, .2), (edge_y + 1.1, -3), (edge_y - .5, -3)], lambda a, b, t: (t, a, b), x - .35, x + .35, GREY*1.1, 'HeroStep'); beam((x, edge_y - .25, z0 + .5), (x, edge_y - .15, z0 + .62), .22, .16, STEEL)
        a = k*2.7; b = k*e; lo, hi = sorted((a + k*.3, b)); Q = grid(lines(lo, hi, 1.35), [-3, 0., .72, z0], lambda u, v: (u, edge_y, v)); plates([q[::-1] for q in Q], shades(GREY*.98, len(Q), .05), 'HeroStep', thick=.05); box(lo, hi, edge_y - .7, edge_y - .03, -3, z0 - .015, GREY*.4, 'HeroStep', 0)
        for z in (z0 + .30, z0 + .52): beam((lo, edge_y - .3, z), (hi, edge_y - .3, z), .04, .04, STEEL)
        for x in lines(lo + .5, hi - .5, 1.35): beam((x, edge_y - .3, z0 - .02), (x, edge_y - .3, z0 + .52), .03, .03, STEEL, up=(0, 1, 0))
    n = 10; r = z0/n
    for i in range(n): box(-2.4, 2.4, edge_y - 2.0, edge_y + (n - 1 - i)*.31, -3 if i == 0 else r*i - .02, r*(i + 1) - (.012 if i == n - 1 else 0), GREY*(1.03 if i % 2 else .97), 'HeroStep', .008)


def doorway(x, y, z0):
    h, t = .72, 2.25; box(x - h - .07, x + h + .07, y - .04, y + .05, z0, z0 + t + .1, FRAME*.95, 'HeroMetal', .004)
    for s in (-1, 1):
        for u, v in ((.12, 1.02), (1.12, 2.16)): a, b = sorted((x + s*.07, x + s*(h - .07))); plates([np.array([(b, y + .056, z0 + u), (a, y + .056, z0 + u), (a, y + .056, z0 + v), (b, y + .056, z0 + v)])], (.035, .045, .05), 'HeroGlass', gap=0, bevel=0, thick=.012)
        beam((x + s*.05, y + .10, z0 + .85), (x + s*.05, y + .10, z0 + 1.35), .03, .03, STEEL, up=(0, 1, 0))


# ---------------------------------------------------------------------------------------------------------------- roof, name
def roof():
    """Zinc in long sheets, flat gutters along the walls, a low ridge in the middle, a step at each fold."""
    e = lambda Y: top(Y) - .62; inn = lambda Y: half(Y) - WALL + .06; g = lambda Y: inn(Y) - 3.6; hi = lambda Y: e(Y) + np.interp(Y, [.8, FOLDS[0], YK], [-.02, .55, .55])*np.interp(Y, [YK - 5, YK], [1, .05]); ridge = lambda Y: hi(Y) + np.interp(Y, [.8, FOLDS[0], YK], [0, .85, .85])*np.interp(Y, [YK - 5, YK], [1, 0])
    Ys = [.7, 6.5] + FOLDS + [YK - 5, YK - .1]
    for i, (a, b) in enumerate(zip(Ys[:-1], Ys[1:])):
        for k in (-1, 1):
            q = [(k*inn(a), a, e(a)), (k*inn(b), b, e(b)), (k*(g(b) - .02), b, e(b)), (k*(g(a) - .02), a, e(a))]; tone = shades(ZINC*.9, 1, .03)[0]; n = 6; Q = grid(np.linspace(0, 1, 4), np.linspace(0, 1, n), lambda u, v: tuple(np.array(q[0])*(1 - u)*(1 - v) + np.array(q[3])*u*(1 - v) + np.array(q[2])*u*v + np.array(q[1])*(1 - u)*v)); plates(Q if k < 0 else [p[::-1] for p in Q], tone, 'HeroRoof', gap=.002, bevel=0, thick=.03)
            up = .06*(len(Ys) - i)*0; cnt = 30; xa = lambda t: np.array([k*g(a)*(1 - t), a, hi(a) + (ridge(a) - hi(a))*t]); xb = lambda t: np.array([k*g(b)*(1 - t), b, hi(b) + (ridge(b) - hi(b))*t]); ts = np.linspace(0, 1, cnt + 1); lift = np.array([0, 0, .07]) 
            Q = [np.array([xa(t0), xa(t1), xb(t1) + lift*0, xb(t0)]) for t0, t1 in zip(ts[:-1], ts[1:])]; plates([p if k < 0 else p[::-1] for p in Q], shades(ZINC, cnt, .035), 'HeroRoof', gap=.002, bevel=0, thick=.04)
            for t in ts[(0 if k < 0 else 0):-1 if k > 0 else None]: beam(xa(t) + [0, .02, .02], xb(t) + [0, -.02, .02], .035, .06, ZINC*.92, 'HeroRoof')
            for t in ts[:-1] + .5/cnt: beam(xa(t) + [0, .02, .006], xb(t) + [0, -.02, .006], .05, .02, ZINC*.97, 'HeroRoof')
            p0, p1 = np.array([k*g(a), a, e(a) - .1]), np.array([k*g(b), b, e(b) - .1]); r0, r1 = np.array([k*g(a), a, hi(a) + .01]), np.array([k*g(b), b, hi(b) + .01]); q = np.array([p0, p1, r1, r0]); plates([q if k > 0 else q[::-1]], ZINC*.8, 'HeroRoof', gap=0, bevel=0, thick=.03)
            if 0 < i < len(Ys) - 1 and i > 1: beam(xa(0) + [0, 0, .05], xa(1) + [0, 0, .05], .16, .13, ZINC*.35, 'HeroRoof')
    low = lambda Y: float(e(Y)) - .06
    body([(-1, .75), (1, .75), (1, YK + .3), (-1, YK + .3)], lambda u, y, t: (u*(inn(y) - .1), y, low(y) - 1.2*(1 - t)), 0, 1, CORE)
    q = [(3., low(3.) - .4), (YK - .5, low(YK) - .4), (YK - .5, ZK - 6.), (73.2, 4.9), (73.2, 1.5), (7.7, 1.5), (7.7, 16.9), (3., 16.9)]; body(q, lambda y, z, t: (t*(half(y) - WALL - .1 - (.9 if y > 60 else 0)), y, z), -1, 1, CORE)
    for x, Y, w_ in VENTS:
        z = float(hi(Y)) + (float(ridge(Y)) - float(hi(Y)))*(1 - abs(x)/float(g(Y))) if abs(x) < g(Y) else float(e(Y)); d = .5
        box(x - w_/2, x + w_/2, Y - d, Y + d, z - .15, z + .62, ZINC*.40, 'HeroRoof', .01); box(x - w_/2 - .2, x + w_/2 + .2, Y - d - .2, Y + d + .2, z + .70, z + .80, ZINC*1.05, 'HeroRoof', .015)
        box(x - w_/2 + .06, x + w_/2 - .06, Y - d + .06, Y + d - .06, z + .6, z + .72, BLACK, 'HeroMetal', 0)
        for v in (.12, .24, .36, .48): box(x - w_/2 - .03, x + w_/2 + .03, Y - d - .03, Y + d + .03, z + v, z + v + .035, ZINC*.5, 'HeroRoof', 0)


def name():
    words = (('HEYDƏR', -15.87, 9.69), ('ƏLİYEV', -3.72, 8.50), ('SARAYI', 6.93, 8.51)); y, z, high = .52, TOP + .20, 1.74
    for w_, x, L in words:
        c.capitals(w_, x, z, y - .15, high, .30, LETTER, 'HeroMetal', L); box(x - .1, x + L + .1, y - .04, y + .04, TOP + .10, TOP + .16, STEEL*.6, 'HeroMetal', 0)
        for u in lines(x + .35, x + L - .35, 1.42):
            box(u - .03, u + .03, y - .05, y + .05, TOP - .02, TOP + .22, STEEL*.6, 'HeroMetal', 0); beam((u, y + .2, z + 1.05), (u, y + 1.45, TOP - .55), .05, .05, STEEL*.6); beam((u, y + .2, z + .35), (u, y + .75, TOP - .5), .04, .04, STEEL*.6)


PARTS = dict(flank=lambda: [flank(k) for k in (-1, 1)], frame=frame, fins=fins, fields=fields, glazing=glazing, foyer_side=lambda: [foyer_side(k) for k in (-1, 1)], canopies=canopies, stairs=stairs, podium=podium, side_houses=side_houses, back=back, ground_floor=ground_floor, roof=roof, name=name)
def build(only=None):
    c.set_origin(0, -BACK_Y, 0)
    for i, (k, f) in enumerate(PARTS.items()):
        if only and k not in only: continue
        c.reseed(1972 + i); m.rng = np.random.default_rng(100 + i); f()


def hull():
    y = lambda v: v - BACK_Y; m.hull.clear(); g = lambda a, b, za, zb, pad=0.: m.hull_prism([(-half(a) - pad, y(a)), (half(a) + pad, y(a)), (half(b) + pad, y(b)), (-half(b) - pad, y(b))], za, zb)
    A = [float(arc(x)) for x in (STAIR_X, 15)]; m.hull_prism([(-29.5, y(STAIR_FOOT + A[0])), (-15, y(STAIR_FOOT + A[1])), (0, y(STAIR_FOOT)), (15, y(STAIR_FOOT + A[1])), (29.5, y(STAIR_FOOT + A[0])), (29.5, y(-9.9 + 7.9)), (-29.5, y(-9.9 + 7.9))], -3, [.1 + .47*(v - STAIR_FOOT)*0 for v in [0]*7])
    m.hull.pop()
    ya, yb = STAIR_FOOT, STAIR_TOP; slope = lambda v: .08 + (v - ya)/(yb - ya)*(FLOOR - .08)
    m.hull_ramp(-15, 15, y(ya + .2), y(yb + .5), -3, .1, FLOOR, 'y')
    for k in (-1, 1): m.hull_ramp(*sorted((k*15, k*29.5)), y(ya + 1.9), y(yb + 2.2), -3, .1, FLOOR, 'y'); m.hull_ramp(*sorted((k*29.5, k*31.35)), y(-6.35), y(-2.9), -3, .28, 2.08, 'y')
    m.hull_prism([(-15, y(yb + .5)), (15, y(yb + .5)), (31.5, y(-2.9)), (30.9, y(50)), (28.5, y(85)), (2.7, y(85)), (-2.7, y(85)), (-28.5, y(85)), (-30.9, y(50)), (-31.5, y(-2.9))], -3, FLOOR - .02)
    m.hull_ramp(-2.7, 2.7, y(85), y(88), -3, TERRACE, .1, 'y')
    m.hull_prism([(-26.6, y(6.6)), (-14, y(2.1)), (0, y(1.4)), (14, y(2.1)), (26.6, y(6.6)), (half(74) - .8, y(74)), (-half(74) + .8, y(74))], FLOOR - .1, 17.)
    g(0, YK, 12, 19.3); g(YK, 66, 4.6, 19.); g(66, 71, 4.6, 14.); g(71, 76, 4.6, 8.5); g(35, YK, 19.2, 22.)
    m.hull_prism([(-26.8, y(31.5)), (-28.3, y(41)), (-25.5, y(50)), (-22, y(50)), (-24, y(31.5))], 1.8, 12); m.hull_prism([(24, y(31.5)), (29.75, y(31.5)), (29.2, y(49)), (22, y(49))], 1.8, 10.6)
