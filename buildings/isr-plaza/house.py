"""ISR Plaza: a granite foot, a shaft with tall blue bays between dark red round posts, a head with deep windows, a set-back storey with quarter-round glass at both ends, and the crown with its two rounded red halves."""
import numpy as np
import curtain as cw, bays, mason
from curtain import lay, unit
from mason import quads
from bays import Way, boxes, panes, rods
from way import wall
from shape import *

STONE, GRANITE, RED = np.array([.600, .490, .400]), np.array([.330, .185, .125]), np.array([.150, .022, .040])
DARK, LINE, BLUE, WHITE = (.013, .014, .016), np.array([.30, .36, .40]), np.array([.20, .42, .56]), np.array([.66, .65, .62])
GLASS = np.array([.96, 1., 1.]); OPEN = [*range(14)]*9 + [*range(14, 24)]; SHUT = range(24, 32)
rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]          # sides: front, east, back, west


# ---- closed bodies pushed through along y -------------------------------------------------
def flat(Q, mat, tone, size=F):
    """Four-cornered faces with their normals from the order of the corners; the picture lies on them by x or y and by height."""
    Q = np.asarray(Q, float); n = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); a = np.where(np.abs(n[:, None, 0:1]) > np.abs(n[:, None, 1:2]), Q[..., 1:2], Q[..., 0:1]); b = np.where(np.abs(n[:, None, 2:3]) > .8, Q[..., 1:2], Q[..., 2:3]); a = np.where(np.abs(n[:, None, 2:3]) > .8, Q[..., 0:1], a)
    lay(mat, Q.reshape(-1, 3), np.repeat(n, 4, 0), quads(len(Q)), (np.concatenate([a, b], 2)/size).reshape(-1, 2), np.broadcast_to(np.asarray(tone, float), (4*len(Q), 3)).copy())


def hoop(out, inn, y0, y1, mat, tone):
    """A frame between two outlines (x, z) that run against the clock seen from the front, from y0 back to y1."""
    o, i = np.asarray(out, float), np.asarray(inn, float); O, I = np.roll(o, -1, 0), np.roll(i, -1, 0); p = lambda a, y: np.column_stack([a[:, 0], np.full(len(a), y), a[:, 1]])
    for q in ((p(o, y0), p(O, y0), p(I, y0), p(i, y0)), (p(o, y1), p(i, y1), p(I, y1), p(O, y1)), (p(o, y0), p(o, y1), p(O, y1), p(O, y0)), (p(i, y0), p(I, y0), p(I, y1), p(i, y1))): flat(np.stack(q, 1), mat, tone)


def log(poly, y0, y1, mat, tone, step=None):
    """A closed body with the outline poly (x, z), bulging outwards everywhere."""
    q = np.asarray(poly, float); m = q.mean(0); p = lambda a, y: np.column_stack([a[:, 0], np.full(len(a), y), a[:, 1]]); r = np.roll(q, -1, 0); mm = np.repeat(m[None], len(q), 0); h = (q + r)/2
    flat(np.stack([p(mm, y0), p(q, y0), p(h, y0), p(r, y0)], 1), mat, tone); flat(np.stack([p(mm, y1), p(r, y1), p(h, y1), p(q, y1)], 1), mat, tone)
    k = np.linspace(y0, y1, 2 if step is None else max(2, int((y1 - y0)/step) + 1))
    for a, b in zip(k[:-1], k[1:]): flat(np.stack([p(q, a), p(q, b), p(r, b), p(r, a)], 1), mat, tone)


ringed = lambda x, z, r, n=36: [(x + r*np.cos(a), z + r*np.sin(a)) for a in np.linspace(0, 2*np.pi, n, endpoint=False)]


def glaze(Q, tone=GLASS, cells=OPEN):
    """Panes given by their corners: foot left, foot right, head right, head left, seen from outside."""
    r = cw.rng; Q = np.asarray(Q, float); m = len(Q); n = unit(np.cross(Q[:, 1] - Q[:, 0] + Q[:, 2] - Q[:, 3], Q[:, 3] - Q[:, 0] + Q[:, 2] - Q[:, 1])); g = unit(n + .002*r.normal(size=(m, 3))); c = r.choice(list(cells), m); e = np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)])
    lay('Glass', Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(m), np.stack([(c[:, None] % 8 + e[None, :, 0])/8, (c[:, None]//8 + e[None, :, 1])/4], 2).reshape(-1, 2), np.repeat(np.clip(np.asarray(tone)*(.93 + .04*r.normal(size=(m, 1))), 0, 1), 4, 0))


# ---- walls and windows --------------------------------------------------------------------
def stone(w, u0, u1, z0, z1, holes=(), mat='Stone', tone=STONE, back=1.1, step=F, face=0.):
    """A wall with holes [(from, to, foot, head)] that stand in columns; laid storey by storey, so that shade can fall on it."""
    cols = {}; x = u0
    for a, b, lo, hi in holes: cols.setdefault((round(a, 4), round(b, 4)), []).append((lo, hi))
    def put(a, b, lo, hi):
        if b - a < .005 or hi - lo < .005: return
        k = np.linspace(lo, hi, max(1, round((hi - lo)/step)) + 1); boxes(w, a, b, k[:-1], k[1:], -back, face, mat, tone, 0., F, own=False)
    for a, b in sorted(cols):
        put(x, a, z0, z1); z = z0
        for lo, hi in sorted(cols[a, b]): put(a, b, z, lo); z = hi
        put(a, b, z, z1); x = b
    put(x, u1, z0, z1)


def sheet(w, u0, u1, Z, wide, d, tone=GLASS, frame=LINE, line=.055, shut=(), out=.05, cells=OPEN, edge=True):
    """Glass from u0 to u1 between lying bars at the heights Z; the rows in `shut` are closed plates of glass before a floor."""
    n = max(1, round((u1 - u0)/wide)); U = np.linspace(u0, u1, n + 1)
    for k, (a, b) in enumerate(zip(Z[:-1], Z[1:])): panes(w, U[:-1], U[1:], a, b, d, tone=tone, cells=list(SHUT if k in shut else cells))
    boxes(w, U[1:-1] - line/2, U[1:-1] + line/2, Z[0], Z[-1], d - .04, d + out, 'Frame', frame)
    for z in Z[1:-1]: boxes(w, u0, u1, z - line*.4, z + line*.4, d - .04, d + out*.6, 'Frame', frame)
    if edge:
        for a, b in ((u0, u0 + line), (u1 - line, u1)): boxes(w, a, b, Z[0], Z[-1], d - .05, d + out*1.2, 'Frame', frame)
        for a, b in ((Z[0], Z[0] + line), (Z[-1] - line, Z[-1])): boxes(w, u0 + line, u1 - line, a, b, d - .05, d + out*1.1, 'Frame', frame)


def posts(w, us, z0, z1, d, r=.40):
    p = w.at(np.asarray(us, float), 0., d); k = np.linspace(z0, z1, max(1, round((z1 - z0)/F)) + 1); mason.turned(list(p[:, 0]), list(-p[:, 1]), [(r, z) for z in k], 18, mat='Red', tone=RED, flat_sides=False)


def bow(w, m, half, Z, d, deep=.55, n=6):
    """A window that bends inwards, as in the middle of the head."""
    t = np.linspace(-1, 1, n + 1); D = d - deep*(1 - t**2); U = m + half*t
    for a, b in zip(Z[:-1], Z[1:]): glaze(np.stack([w.at(U[:-1], a, D[:-1]), w.at(U[1:], a, D[1:]), w.at(U[1:], b, D[1:]), w.at(U[:-1], b, D[:-1])], 1), cells=range(14))
    p = w.at(U[1:-1], 0., D[1:-1]); mason.turned(list(p[:, 0]), list(-p[:, 1]), [(0., Z[0]), (.045, Z[0]), (.045, Z[-1]), (0., Z[-1])], 6, mat='Frame', tone=LINE)
    for z in Z[1:-1]:
        for k in range(n): boxes(Way([w.at(U[k], 0, D[k])[:2], w.at(U[k + 1], 0, D[k + 1])[:2]]), 0, float(np.hypot(*(w.at(U[k + 1], 0, D[k + 1]) - w.at(U[k], 0, D[k]))[:2])), z - .02, z + .02, -.03, .03, 'Frame', LINE)


# ---- the parts ----------------------------------------------------------------------------
def shaft():
    P = [(-X, -Y + FOLD), (-PIER[1], -Y), (PIER[1], -Y), (X, -Y + FOLD), (X, Y - FOLD), (PIER[1], Y), (-PIER[1], Y), (-X, Y - FOLD), (-X, -Y + FOLD)]; w = bays.loop(P); s = w.s; Z = np.array([FOOT + F*k + t for k in range(10) for t in (0., 1.28)] + [HEAD]); shut = range(0, 20, 2)
    bays.core([(x*(X - 2.9)/X, y*(Y - 2.9)/Y) for x, y in P[:-1]], FOOT - .4, HEAD + .3)
    for i in (1, 5):
        c = (s[i] + s[i + 1])/2; stone(w, s[i - 1], s[i], FOOT, HEAD); stone(w, s[i + 1], s[i + 2], FOOT, HEAD)
        for q in (-1, 1): a, b = sorted((c + q*SLOT, c + q*PIER[0])); stone(w, a, b, FOOT, HEAD, back=2.8)
        for q in (-1, 1):
            m = [PIER[0], *POSTS, PIER[1]]
            for a, b in zip(m[:-1], m[1:]): a, b = sorted((c + q*a, c + q*b)); sheet(w, a, b, Z, 1.05, -DEEP, shut=shut, edge=False)
            posts(w, [c + q*x for x in POSTS], FOOT, HEAD, -DEEP + .12)
        # the slot: a white bar and a window in every storey
        for k in range(10):
            hi = 42.8 + F - F*k; lo = hi - 2.1; hi = min(hi, HEAD); boxes(w, c - SLOT, c + SLOT, max(lo - (F - 2.1), FOOT), lo, -2.8, -1.55, 'Stone', STONE*1.03, 0., F, own=False)
            if hi > lo + .3: sheet(w, c - SLOT, c + SLOT, [lo, hi], 1.33, -2.3)
    for i in (3, 7):
        c = (s[i] + s[i + 1])/2; stone(w, s[i], s[i + 1], FOOT, HEAD, [(c - SIDE, c + SIDE, FOOT, HEAD)]); q = SIDEPOSTS if i == 3 else [-x for x in SIDEPOSTS]; m = [-SIDE, *sorted(q), SIDE]
        for a, b in zip(m[:-1], m[1:]): sheet(w, c + a, c + b, Z, 1.05, -DEEP, shut=shut, edge=False)
        posts(w, [c + x for x in q], FOOT, HEAD, -DEEP + .12)
        u = s[i] + .75 if i == 3 else s[i + 1] - .75; boxes(w, u - .42, u + .42, FOOT, 39.3, -.1, .36, 'Stone', STONE*1.02, 0., F, own=False); boxes(w, u - .46, u + .46, 39.3, 39.42, -.1, .42, 'Frame', DARK); boxes(w, u - .05, u + .05, FOOT, 39.3, .30, .375, 'Frame', DARK)          # a duct up the side, near the front


def head():
    a, b = X + .06, Y + .06; w = bays.loop(rect(-a, a, -b, b)); s = w.s; bays.core([(-a + 2.4, -b + 2.4), (a - 2.4, -b + 2.4), (a - 2.4, b - 2.4), (-a + 2.4, b - 2.4)], HEAD + .35, EDGE - .5)
    for i in (0, 2):
        c = (s[i] + s[i + 1])/2; mid = [(c - SLOT + .2, c + SLOT - .2, lo, hi) for hi, lo in ((57.6, 51.8), (50.6, 48.3))]; holes = [(*sorted((c + q*PIER[0], c + q*PIER[1])), lo, hi) for q in (-1, 1) for hi, lo in ROWS]
        stone(w, s[i], s[i + 1], HEAD, EDGE, holes + mid, back=1.5)
        for q in (-1, 1):
            for hi, lo in ROWS:
                m = [PIER[0], *POSTS, PIER[1]]
                for e, f in zip(m[:-1], m[1:]): e, f = sorted((c + q*e, c + q*f)); sheet(w, e, f, [lo, lo + .55, hi], 1.05, -1.15)
                posts(w, [c + q*x for x in POSTS], lo - .01, hi + .01, -1.0)
        for e, f, lo, hi in mid: bow(w, c, (f - e)/2, np.linspace(lo, hi, 4 if hi - lo > 4 else 2), -.75)
    for i in (1, 3):
        c = (s[i] + s[i + 1])/2; holes = [(c - SIDE, c + SIDE, lo, hi) for hi, lo in SIDEROWS]; q = SIDEPOSTS if i == 1 else [-x for x in SIDEPOSTS]; m = [-SIDE, *sorted(q), SIDE]; ports = [(c + k*10.15, 0) for k in (-1, 1)]
        stone(w, s[i], s[i + 1], HEAD, EDGE, holes, back=1.5)
        for hi, lo in SIDEROWS:
            for e, f in zip(m[:-1], m[1:]): sheet(w, c + e, c + f, [lo, lo + .55, hi], 1.05, -1.15)
            posts(w, [c + x for x in q], lo - .01, hi + .01, -1.0)
        for z in (56.2, 52.9, 49.7):          # round windows, set on the wall with a rim
            for u, _ in ports:
                t = np.linspace(0, 2*np.pi, 25); r = .80; o = np.stack([w.at(u + r*np.cos(t), z + r*np.sin(t), .035)], 0)[0]; m0 = w.at(u, z, .035); glaze(np.stack([np.repeat(m0[None], 12, 0), o[0:24:2], o[1:25:2], o[2:26:2]], 1), cells=[24, 25])
                R = [w.at(u + k*np.cos(t), z + k*np.sin(t), d) for k, d in ((.78, .0), (.78, .10), (.93, .10), (.93, .0))]
                for A, B in zip(R[:-1], R[1:]): flat(np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1)[:, ::-1], 'Frame', LINE*.6)
                flat(np.stack([R[3][:-1], R[3][1:], R[0][1:], R[0][:-1]], 1)[:, ::-1], 'Frame', LINE*.6)
    cw.top([(-a + 1.4, -b + 1.4), (a - 1.4, -b + 1.4), (a - 1.4, b - 1.4), (-a + 1.4, b - 1.4)], EDGE - .28, 'Pave', (.36, .33, .29), True, 2.4)
    cw.top([(-a, -b), (a, -b), (a, b), (-a, b)], HEAD + .012, 'Stone', STONE*.9, False, F)
    e = bays.loop(rect(-a + .35, a - .35, -b + .35, b - .35)); rods(e, 0, e.long, np.array([EDGE + .45, EDGE + .85]), 0., .045, tone=WHITE); k = np.linspace(.4, e.long - .4, 74); boxes(e, k - .02, k + .02, EDGE - .02, EDGE + .86, -.02, .02, 'Frame', WHITE)


def top():
    h, y0, y1, z1 = ATTIC; q = 3.6; z0 = EDGE - .3; P = [(-h, y0), (-q, y0), (-q, y0 + 1.1), (q, y0 + 1.1), (q, y0), (h, y0), (h, y1), (-h, y1), (-h, y0)]; w = bays.loop(P); s = w.s; bays.core([(-h + 1., y0 + 2.4), (h - 1., y0 + 2.4), (h - 1., y1 - 1.), (-h + 1., y1 - 1.)], z0, z1 - .3)
    F0 = lambda i, L: [(s[i] + a, s[i] + b, 60.0, 61.65) for a, b in L]; L = F0(0, [(2.85, 9.35)]); M = F0(2, [(.75, 6.75)]); R = F0(4, [(.75, 7.0)]); B = F0(6, [(1.6 + 5.*k, 5.6 + 5.*k) for k in range(5)])
    for i, H in ((0, L), (1, []), (2, M), (3, []), (4, R), (5, []), (6, B), (7, [])):
        stone(w, s[i], s[i + 1], z0, z1, H, back=.5)
        for a, b, lo, hi in H: sheet(w, a, b, [lo, hi], 1.6, -.3)
    inn = [(-h + .45, y0 + 1.55), (h - .45, y0 + 1.55), (h - .45, y1 - .45), (-h + .45, y1 - .45)]; cw.top(inn, z1 - .25, 'Pave', (.36, .33, .29), True, 2.4)
    for k in (-1, 1): cw.top([(k*(q + h)/2 - (h - q)/2 + .4, y0 + .4), (k*(q + h)/2 + (h - q)/2 - .4, y0 + .4), (k*(q + h)/2 + (h - q)/2 - .4, y0 + 1.6), (k*(q + h)/2 - (h - q)/2 + .4, y0 + 1.6)], z1 - .245, 'Pave', (.36, .33, .29), True, 2.4)
    # quarter-round glass along both sides
    r, n = 2.95, 7; t = np.linspace(0, np.pi/2, n + 1); Y0, Y1 = y0 + .12, y1 - .12; ys = np.linspace(Y0, Y1, 15)
    for k in (-1, 1):
        x, z = k*(h + r*np.cos(t)), z0 + .03 + r*np.sin(t)*.985
        for a, b in zip(ys[:-1], ys[1:]):
            f = (a, b) if k > 0 else (b, a); glaze(np.stack([np.column_stack([x[i], np.full(n, y), z[i]]) for i, y in ((slice(0, -1), f[0]), (slice(0, -1), f[1]), (slice(1, None), f[1]), (slice(1, None), f[0]))], 1), cells=range(14))
        o, i_ = [np.column_stack([k*(h + g*np.cos(t)), z0 + .03 + g*np.sin(t)*.985]) for g in (r + .05, r - .06)]
        for y in ys:                               # ribs
            c = np.concatenate([o, i_[::-1]]); c = c if k > 0 else c[::-1]; d = .045 if y in (Y0, Y1) else .025; m = len(o)
            for j in range(n): log([o[j], o[j + 1], i_[j + 1], i_[j]] if k > 0 else [i_[j], i_[j + 1], o[j + 1], o[j]], y - d, y + d, 'Frame', LINE)
        for y, u in ((Y0, 1), (Y1, -1)):           # the two ends
            g, H = r*np.cos(t)[::-1], r*np.sin(t)[::-1]*.985; Q = np.array([[(k*(h + a), y, z0 + .03), (k*(h + b), y, z0 + .03), (k*(h + b), y, z0 + .03 + c), (k*(h + a), y, z0 + .03 + d)] for a, b, d, c in zip(g[:-1], g[1:], H[:-1], H[1:])]); Q = Q if k*u > 0 else Q[:, [1, 0, 3, 2]]; glaze(Q, cells=range(14))
        log([(k*h - k*.05, z0), (k*(h + r*.9), z0), (k*(h + r*.62), z0 + r*.62), (k*h - k*.05, z0 + r*.9)][::k], Y0 + .3, Y1 - .3, 'Dark', DARK)
    # the box under the crown
    h, y0, y1, zz = BOX; w = bays.loop(rect(-h, h, y0, y1)); stone(w, 0, w.s[1], z1 - .3, zz, back=.4); [stone(w, a, b, z1 - .3, zz, back=.4) for a, b in zip(w.s[1:-1], w.s[2:])]; cw.top([(-h + .3, y0 + .3), (h - .3, y0 + .3), (h - .3, y1 - .3), (-h + .3, y1 - .3)], zz - .2, 'Pave', (.36, .33, .29), True, 2.4)
    for i in (1, 3): u = (w.s[i] + w.s[i + 1])/2; boxes(w, u - 1.1, u + .2, z1 + .6, z1 + 1.7, .0, .04, 'Frame', DARK); rods(w, u - 1.05, u + .15, z1 + .75 + .16*np.arange(6), .05, .05, tone=(.12, .12, .12))


def crown():
    a, b, y0, y1, top = CROWN; z0 = BOX[3] - .25; r = 3.5
    def outline(k, inset, foot=0.):
        x0, x1, zt, rr = a + inset, b - inset, top - inset, r - inset*.6; t = np.linspace(0, np.pi/2, 11); q = [(x0, z0 + foot), (x1, z0 + foot), *[(x1 - rr + rr*np.cos(s), zt - rr + rr*np.sin(s)) for s in t], (x0, zt)]; q = np.array(q)*[k, 1]; return q if k > 0 else q[::-1]
    for k in (-1, 1):
        hoop(outline(k, 0.), outline(k, .52, .95), y0, y0 + .55, 'Stone', STONE); hoop(outline(k, 0.), outline(k, .52, .95), y1 - .55, y1, 'Stone', STONE*.98); log(outline(k, .14, -.05), y0 + .16, y1 - .16, 'Red', RED, 1.2); log(np.array([(k*(a - .012), NOTCH - .3), (k*(a + .3), NOTCH - .3), (k*(a + .3), top - .03), (k*(a - .012), top - .03)])[::k], y0 + .5, y1 - .5, 'Stone', STONE)
        for y in np.arange(y0 + .95, y1 - .7, .42): hoop(outline(k, .06, -.02), outline(k, .20, .05), y - .035, y + .035, 'Red', RED*.75)
        inn = outline(k, .52, .95)
        for z in np.arange(z0 + 1.2, top - .7, .30):          # courses on the red fields
            xs = [p[0] + (q[0] - p[0])*(z - p[1])/(q[1] - p[1]) for p, q in zip(inn, np.roll(inn, -1, 0)) if (p[1] - z)*(q[1] - z) < 0]; u, v = min(xs) + .01, max(xs) - .01; [boxes(Way(l), 0, v - u, z - .012, z + .012, -.02, .018, 'Red', RED*.55) for l in ([(u, y0 + .16), (v, y0 + .16)], [(v, y1 - .16), (u, y1 - .16)])]
    stone(Way([(-a - .1, y0 + .02), (a + .1, y0 + .02)]), 0, 2*a + .2, z0 - .02, NOTCH, back=y1 - y0 - .04); log(ringed(0., z0 + 2.2, 1.05), y0 - .05, y0 + .1, 'Red', RED); log(ringed(0., z0 + 2.2, 1.05), y1 - .1, y1 + .05, 'Red', RED)
    # dishes and masts
    for x, y, z, q in ((-11.6, -4.2, 67.3, 1.05), (-9.4, -3.2, 67.2, .95), (-10.6, .8, 67.6, 1.35), (10.2, -4.6, 66.7, .8), (11.4, 1.5, 67.3, 1.1)):
        log(ringed(x, z, q, 24), y, y + .10, 'Frame', WHITE*.62); log(ringed(x, z, q*.8, 24), y - .03, y + .05, 'Frame', WHITE*.52); mason.turned(x, -(y + .35), [(.07, BOX[3] - .25), (.07, z), (0., z)], 8, mat='Frame', tone=(.3, .3, .3), flat_sides=False); boxes(Way([(x - .06, y + .1), (x + .06, y + .1)]), 0, .12, z - .12, z - .02, -.3, .02, 'Frame', (.3, .3, .3))
    for x, y, z in ((-4.4, 1.5, 79.0), (-3.7, 1.5, 78.0), (-4.05, 2.1, 78.5), (4.6, 0., 75.6), (11.8, -3., 68.8)):
        lo = top - .2 if abs(x) < 6 else BOX[3] - .25; mason.turned(x, -y, [(.05, lo), (.03, z), (0., z)], 6, mat='Frame', tone=(.42, .40, .40), flat_sides=False)
    for z in np.arange(73., 77.8, .8): log([(-4.42, z), (-3.68, z), (-3.68, z + .04), (-4.42, z + .04)], 1.48, 1.52, 'Frame', (.42, .40, .40))


def foot():
    """Two storeys of polished granite with pale blue window frames; the door under a white curved roof."""
    w = bays.loop(rect(-X - .02, X + .02, -Y - .02, Y + .02)); s = w.s; T = FOOT - .02; bays.core([(-X + 1.6, -Y + 1.6), (X - 1.6, -Y + 1.6), (X - 1.6, Y - 1.6), (-X + 1.6, Y - 1.6)], -3., FOOT - .5)
    cols = [(-19.9, -15.7), (-14.5, -10.3), (-9.3, -5.1), (-4.1, 4.1), (5.1, 9.3), (10.3, 14.5), (15.7, 19.9)]; side = [(-11.4, -7.8), (-6.6, -3.), (-1.8, 1.8), (3., 6.6), (7.8, 11.4)]
    for i, C in ((0, cols), (1, side), (2, cols), (3, side)):
        c = (s[i] + s[i + 1])/2; door = [3] if i == 0 else [1, 3] if i == 2 else []; H = [(c + a, c + b, .02 if k in door else .75, 4.3) for k, (a, b) in enumerate(C)] + [(c + a, c + b, 5.3, 8.4) for a, b in C]
        stone(w, s[i], s[i + 1], -3., T, H, 'Granite', GRANITE, .9); boxes(w, s[i], s[i + 1], T, FOOT + .02, -1.2, .0, 'Granite', GRANITE, 0., F, own=False)
        for a, b, lo, hi in H:
            if lo > .5: sheet(w, a, b, [lo, lo + (hi - lo)*.68, hi], 1.4, -.42, frame=BLUE, line=.09)
            elif i == 0: sheet(w, a, b, [.08, 2.75, hi], 1.64, -.42, frame=BLUE, line=.09, cells=range(14)); boxes(w, c - .10, c - .04, .9, 1.9, -.4, -.27, 'Frame', WHITE); boxes(w, c + .04, c + .10, .9, 1.9, -.4, -.27, 'Frame', WHITE); boxes(w, a, b, -3., .08, -1.2, 1.4, 'Granite', GRANITE*1.1)
            else: boxes(w, a, b, .02, hi, -.7, -.45, 'Frame', LINE*.6); rods(w, a + .02, b - .02, np.arange(.3, hi, .3), -.44, .05, tone=LINE*.4)
        for k in range(len(C) - 1): m = c + (C[k][1] + C[k + 1][0])/2; boxes(w, m - .28, m + .28, -3., 8.9, -.2, .16, 'Granite', GRANITE*.92, 0., F, own=False)
        boxes(w, s[i] + .3, s[i + 1] - .3, 8.9, 9.25, -.2, .20, 'Granite', GRANITE*.9, 0., F, own=False)
    # the roof over the door: white plates on a quarter circle
    r, x, yb = 2.3, 5.2, -Y - .19; t = np.linspace(0, np.pi/2, 9); o, i_ = [[(yb - g*np.cos(k), 4.45 + (g - .0)*np.sin(k)*.78) for k in t] for g in (r, r - .10)]; n = 8; U = np.linspace(-x, x, n + 1)
    for u, v in zip(U[:-1] + .006, U[1:] - .006):
        for j in range(8):
            q = [o[j], o[j + 1], i_[j + 1], i_[j]]; A, B = [np.array([(e, y, z) for y, z in q]) for e in (u, v)]; m = np.concatenate([A, B]).mean(0); Q = np.array([A, B, *[(A[k], B[k], B[(k + 1) % 4], A[(k + 1) % 4]) for k in range(4)]]); g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); f = ((Q.mean(1) - m)*g).sum(1) < 0; Q[f] = Q[f][:, ::-1]; flat(Q, 'White', WHITE)
    e = Way([(-x, yb - r + .06), (x, yb - r + .06)]); boxes(e, 0, 2*x, 4.36, 4.449, -.06, .06, 'Frame', BLUE); mason.turned([-x + .3, x - .3, -1.9, 1.9], [-(yb - r + .06)]*4, [(.09, -3.), (.09, 4.40), (0., 4.40)], 12, mat='Frame', tone=BLUE, flat_sides=False)
