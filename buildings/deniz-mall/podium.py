"""The dark metal foot: four long slopes with a wide flat arch each, the corners with their stairs, the shops under the arches, the terrace on top."""
import numpy as np
import shape as S
import curtain as cw, lattice as lt
from curtain import unit
from shape import out
from shells import grid
from fronts import _quad, WHITE

ZINC, HOOD, DARK, POST, DECK = (.150, .156, .170), (.74, .74, .71), (.02, .021, .023), (.40, .41, .41), (.33, .32, .30)
UP, DIAG = np.array([0, 0, 1.]), 2**.5*S.STAIR
slope = lambda z: S.FOOT_Y - S.SLOPE*np.asarray(z, float)
arch = lambda x: S.ARCH_TOP - (S.ARCH_TOP - S.ARCH_END)*(np.asarray(x, float)/S.ARCH_X)**2
Z_TOP = (S.FOOT_Y - S.TOP_Y)/S.SLOPE; Z_K = 11.5; Z_E = S.ARCH_END; Y_K = float(slope(Z_K)); X_K = Y_K - DIAG; X_F = S.ARCH_Y - DIAG; X_B = 46.; PEAK = (53., 53., 13.6)


def side(k):
    P = lambda x, y, z: out(np.stack(np.broadcast_arrays(np.asarray(x, float), y, z), -1), k); o = out(np.array([0, 1., 0]), k); n = unit(out(np.array([0, 1., S.SLOPE]), k)); e = out(np.array([1., 0, 0]), k); r = cw.rng
    top = lambda x: np.interp(np.abs(x), [0, X_B, X_K, X_F], [Z_TOP, Z_TOP, Z_K, Z_E]); low = lambda x: np.where(np.abs(x) < S.ARCH_X - 1e-6, arch(x), Z_E)
    # the slope, in fields as wide as three sheets; the arch is cut out of it
    X = np.concatenate([-np.array([X_F, 61.5, 59., X_K, 53., S.ARCH_X]), np.linspace(-S.ARCH_X, S.ARCH_X, 51)[1:-1], np.array([S.ARCH_X, 53., X_K, 59., 61.5, X_F])])
    for a, b in zip(X[:-1], X[1:]):
        m = (a + b)/2; la, lb = (Z_E, Z_E) if abs(m) > S.ARCH_X else (float(arch(a)), float(arch(b))); ta, tb = float(top(a)), float(top(b)); q = [(a, la), (b, lb), (b, tb), (a, ta)]; q = [p for i, p in enumerate(q) if i == 0 or p != q[i - 1]]
        if ta - la < 1e-6: q = [(a, la), (b, lb), (b, tb)]
        if tb - lb < 1e-6: q = [(a, la), (b, lb), (a, ta)]
        q = np.array(q); w = P(q[:, 0], slope(q[:, 1]), q[:, 1]); cw.plate(w if np.cross(w[1] - w[0], w[2] - w[0])@n > 0 else w[::-1], n, 'Zinc', ZINC, uv=(q if np.cross(w[1] - w[0], w[2] - w[0])@n > 0 else q[::-1])*[1/6., 1.562/6.] + k*.17)
    # foot below the paving, at the slopes and at the cheeks of the arch
    for s in (1, -1):
        for z0, z1 in ((0, Z_E), (-3.2, 0)):
            a, b = S.ARCH_X, X_F; q = [P(s*a, S.ARCH_Y, z0), P(s*b, S.ARCH_Y, z0), P(s*b, S.ARCH_Y, z1), P(s*a, S.ARCH_Y, z1)]; _quad(q, o, 'Zinc', ZINC, uv=np.array([(a, z0), (b, z0), (b, z1), (a, z1)])/6.)
            q = [(S.ARCH_Y, z0), (S.SHOP_Y - .3, z0), (S.SHOP_Y - .3, z1), (S.ARCH_Y, z1)]; _quad([P(s*S.ARCH_X, y, z) for y, z in q], -e*s, 'Zinc', ZINC, uv=np.array(q)/6.)
    # the white hood over the arch: top, front edge, under side
    x = np.linspace(-S.ARCH_X, S.ARCH_X, 81); z = arch(x); y0 = slope(z + .16) - .05; u = np.stack([x/3., x*0], 1)
    rows = [P(x, y0, z + .16), P(x, S.ARCH_Y, z + .16), P(x, S.ARCH_Y, z - .22), P(x, S.ARCH_Y - .25, z - .28), P(x, S.SHOP_Y - .4, z - .28)]
    for a, b, f in zip(rows[:-1], rows[1:], (UP, o, -UP, -UP)): grid('White', np.stack([a, b]), np.stack([u, u + np.stack([x*0, np.linalg.norm(b - a, axis=1)/3.], 1)]), HOOD, f)
    for i, m in ((0, -1), (-1, 1)): _quad([P(x[i], y0[i], z[i] + .16), P(x[i], S.ARCH_Y, z[i] + .16), P(x[i], S.ARCH_Y, z[i] - .01), P(x[i], y0[i], z[i] - .01)], e*m, 'White', HOOD)
    # shops: glass in posts, two white columns, a dark floor line, doors in the middle
    f = lt.Face(lambda a, b: P(a, S.SHOP_Y, b), o, lambda a, b: np.minimum(arch(np.clip(a, -S.ARCH_X, S.ARCH_X)) - .18 - b, S.ARCH_X - .02 - np.abs(a))); A = np.arange(-25, 26)*2.; b0, b1 = np.array([.12, 2.8, 4.7, 6.6, 8.5]), np.array([2.8, 4.7, 6.6, 8.5, 10.4])
    lt.panes(f, A, b0, b1, mat='Glass', kind='room', tilt=.0022, bow=.002, even=.10); lt.uprights(f, A, b0, b1, wide=.10, out=.10, deep=.05, mat='Frame', tone=POST); lt.ledges(f, A, b0, wide=.10, out=.08, deep=.05, mat='Frame', tone=POST)
    _quad([P(-S.ARCH_X, S.SHOP_Y + .02, .13), P(S.ARCH_X, S.SHOP_Y + .02, .13), P(S.ARCH_X, S.SHOP_Y + .02, -3.2), P(-S.ARCH_X, S.SHOP_Y + .02, -3.2)], o, 'Dark', DARK)
    for x in (-26., 26.): t = float(arch(x)) - .2; cw.strip([P(x, S.SHOP_Y, -3.2), P(x, S.SHOP_Y, t)], [e]*2, [o]*2, ((-.55, .55), (.05, .95)), mat='White', tone=WHITE)
    x = np.linspace(-S.ARCH_X - .1, S.ARCH_X + .1, 41); w = np.stack([P(x, S.SHOP_Y - .25, x*0 - .2), P(x, S.SHOP_Y - .25, arch(x) - .1)]); grid('Dark', w, np.stack([np.stack([x/3., x*0], 1), np.stack([x/3., x*0 + 2], 1)]), DARK, o)
    for c in (-31., -1.5, 28.): _porch(P, e, o, c)
    # rows of dark louvred windows near both ends, high in the slope
    for s in (1, -1):
        for i in range(7):
            a, b = s*(34.6 + 2.35*i), s*(36.65 + 2.35*i); w = [P(a, slope(10.65), 10.65), P(b, slope(10.65), 10.65), P(b, slope(11.45), 11.45), P(a, slope(11.45), 11.45)]; _quad([p + n*.025 for p in w], n, 'Dark', (.035, .037, .042))
            for t in np.linspace(10.75, 11.35, 5): cw.strip([P(a, slope(t), t), P(b, slope(t), t)], [unit(np.cross(n, e))]*2, [n]*2, ((-.035, .035), (.0, .07)), mat='Dark', tone=np.array(ZINC)*.8)
    # edge of the terrace: a flat cap and its inner face; two small wedge-shaped roof lights near each end
    x = np.array([-X_B, X_B]); _quad([P(-X_B, S.TOP_Y, Z_TOP), P(X_B, S.TOP_Y, Z_TOP), P(X_B, S.TOP_Y - .5, Z_TOP), P(-X_B, S.TOP_Y - .5, Z_TOP)], UP, 'Zinc', np.array(ZINC)*1.1); _quad([P(-X_B, S.TOP_Y - .5, Z_TOP), P(X_B, S.TOP_Y - .5, Z_TOP), P(X_B, S.TOP_Y - .5, S.DECK), P(-X_B, S.TOP_Y - .5, S.DECK)], -o, 'Zinc', ZINC)
    for s in (1, -1): _quad([P(s*X_B, S.TOP_Y - .5, S.DECK), P(s*X_B, S.TOP_Y, S.DECK), P(s*X_B, S.TOP_Y, Z_TOP), P(s*X_B, S.TOP_Y - .5, Z_TOP)], e*s, 'Zinc', ZINC)
    for s in (1, -1):
        for a in (37.6, 42.2):
            a0, a1, y0, y1, h = s*a, s*(a + 3.9), S.TOP_Y - .02, S.TOP_Y - 1.5, 1.0; t = Z_TOP - .01; p = [P(a1, y0, t), P(a1, y0, t + h), P(a1, y1, t + h), P(a1, y1, t), P(a0, y0, t), P(a0, y1, t)]; m = (a1 - a0)/2
            _quad([p[0], p[1], p[2], p[3]], e*s, 'Dark', DARK); _tri(p[0], p[1], p[4], o, 'Dark', DARK); _tri(p[3], p[2], p[5], -o, 'Zinc', ZINC); _quad([p[1], p[2], p[5], p[4]], UP, 'Zinc', np.array(ZINC)*1.15); _quad([p[0], p[3], p[5], p[4]], -UP, 'Zinc', np.array(ZINC)*.6)


def _porch(P, e, o, c):
    """A pair of doors under a flat canopy."""
    for x in (0, 1.5, 3.): cw.strip([P(c + x, S.SHOP_Y, 0), P(c + x, S.SHOP_Y, 2.75)], [e]*2, [o]*2, ((-.08, .08), (.02, .30)), mat='White', tone=WHITE)
    cw.strip([P(c - .5, S.SHOP_Y, 2.86), P(c + 3.5, S.SHOP_Y, 2.86)], [UP]*2, [o]*2, ((-.12, .12), (.04, 1.5)), mat='White', tone=WHITE)
    for x in (.09, 1.59): _quad([P(c + x, S.SHOP_Y + .13, .05), P(c + x + 1.32, S.SHOP_Y + .13, .05), P(c + x + 1.32, S.SHOP_Y + .13, 2.74), P(c + x, S.SHOP_Y + .13, 2.74)], o, 'Glass', (1., 1., 1.), uv=((.505, .01), (.62, .01), (.62, .24), (.505, .24)))


def _tri(a, b, c, f, mat, tone, size=6.):
    p = np.array([a, b, c]); n = np.cross(p[1] - p[0], p[2] - p[0]); p, n = (p[::-1], -n) if n@np.asarray(f) < 0 else (p, n); cw.plate(p, n, mat, tone, size=size)


def corner(k):
    """The corner to the right of side k, in the axes of the shell over it: x across, y outwards along the stairs."""
    c = k + 1; h = 2**-.5; W = S.STAIR; g = lambda x, y, z: out(np.array([x, y, z], float), c); D = lambda x, y, z, m=1: g(m*(y - x)*h, (x + y)*h, z)          # from the axes of the side to those of the corner
    pk = D(*PEAK); K = [D(X_K, Y_K, Z_K, m) for m in (1, -1)]; T = [D(X_B, S.TOP_Y, Z_TOP, m) for m in (1, -1)]; o = g(0, 1, 0); e = g(1, 0, 0)
    for m in (0, 1): _tri(T[m], K[m], pk, UP, 'Zinc', np.array(ZINC)*1.08); _quad([T[m], pk, pk*[1, 1, 0] + UP*S.DECK, T[m]*[1, 1, 0] + UP*S.DECK], -o, 'Zinc', ZINC)
    _tri(K[0], K[1], pk, UP, 'Zinc', np.array(ZINC)*1.15); rk, rf = (X_K + Y_K)*h, (X_F + S.ARCH_Y)*h; z0, r0, r1 = 9.6, rf - .3, 80.2; rp = (PEAK[0]*2)*h; Rw = 78.4
    # the sharp front edge of the roof over the stairs, and its under side
    _quad([K[0], K[1], K[1] - UP*.5, K[0] - UP*.5], o, 'Zinc', ZINC); _quad([K[0] - UP*.5, K[1] - UP*.5, g(-W, Rw - .2, Z_K + .7), g(W, Rw - .2, Z_K + .7)], -UP, 'Dark', (.10, .10, .11))
    # stairs
    n = 60; dy, dz = (r0 - r1)/n, z0/n
    for i in range(n): y = r0 - dy*i; z = dz*(i + 1); _quad([g(-W, y, z), g(W, y, z), g(W, y, z - dz), g(-W, y, z - dz)], o, 'Deck', np.array(DECK)*.8, ); _quad([g(-W, y, z), g(W, y, z), g(W, y - dy, z), g(-W, y - dy, z)], UP, 'Deck', DECK)
    _quad([g(-W, r1, z0), g(W, r1, z0), g(W, Rw, z0), g(-W, Rw, z0)], UP, 'Deck', DECK); _quad([g(-W, r0, 0), g(W, r0, 0), g(W, r0, -3.2), g(-W, r0, -3.2)], o, 'Deck', np.array(DECK)*.8)
    # the doors at their head
    for i in range(5): a, b = -W + 2*i + .06, -W + 2*i + 1.94; _quad([g(a, Rw, z0 + .05), g(b, Rw, z0 + .05), g(b, Rw, Z_K + .75), g(a, Rw, Z_K + .75)], o, 'Glass', (1., 1., 1.), uv=((.505, .01), (.62, .01), (.62, .24), (.505, .24)))
    for i in range(6): cw.strip([g(-W + 2*i, Rw, z0), g(-W + 2*i, Rw, Z_K + .8)], [e]*2, [o]*2, ((-.07, .07), (-.05, .12)), mat='Frame', tone=POST)
    # cheeks on both sides of the stairs, with a rail; two more rails in the middle
    for m in (1, -1):
        q = [g(m*W, Rw - .2, -3.2), g(m*W, rf, -3.2), g(m*W, rf, Z_E), g(m*W, rk, Z_K), g(m*W, Rw - .2, Z_K + .75)]; q = np.array(q if np.cross(q[1] - q[0], q[2] - q[0])@(-m*e) > 0 else q[::-1]); cw.plate(q, -m*e, 'Zinc', np.array(ZINC)*.9, size=6.)
        _quad([g(m*W, r0, -3.2), g(m*W, rf, -3.2), g(m*W, rf, Z_E), g(m*W, r0, Z_E)], o, 'Zinc', ZINC) if rf - r0 > 1. else None
        # a long three-cornered window beside the edge of the stairs, in the slope
        on = lambda x, z: D(x, float(slope(z)), z, m); nn = unit(np.cross(on(58., 7.) - on(52., 7.), on(55., 10.) - on(55., 7.))); nn = nn if nn[2] > 0 else -nn; ed = lambda z: float(slope(z)) - DIAG
        _tri(on(ed(10.7) - 1.1, 10.7) + nn*.03, on(ed(10.7) - 3.3, 10.7) + nn*.03, on(ed(5.2) - 1.0, 5.2) + nn*.03, nn, 'Bud', (.10, .13, .15)); w = [on(ed(10.7) - 1.0, 10.8), on(ed(10.7) - 3.6, 10.8), on(ed(5.) - .95, 4.95)]
        for a, b in ((0, 1), (1, 2), (2, 0)): t = unit(w[b] - w[a]); cw.strip([w[a] + nn*.005*a, w[b] + nn*.005*a], [np.cross(nn, t)]*2, [nn]*2, ((-.07, .07), (-.02, .10)), mat='Dark', tone=np.array(ZINC)*.7)
    for x in (-W + .25, -1.7, 1.7, W - .25):
        a, b = g(x, r0 + .1, 1.0), g(x, r1, z0 + 1.0); t = unit(b - a); cw.strip([a, b], [e]*2, [np.cross(t, e)]*2, ((-.035, .035), (-.035, .035)), mat='Frame', tone=(.62, .62, .60))
        for s in np.linspace(.02, .98, 9): p = a + (b - a)*s; cw.strip([p - UP*1.12, p], [e]*2, [o]*2, ((-.025, .025), (-.025, .025)), mat='Frame', tone=(.55, .55, .54), caps=False)


def terrace():
    p = []
    for k in range(0, 8, 2): p += [out(np.array([x, y, S.DECK]), k) for x, y in ((-X_B, S.TOP_Y - .5), (X_B, S.TOP_Y - .5))] + [out(np.array([0, PEAK[0]*2**.5, S.DECK]), k + 1)]
    for a, b in zip(p, p[1:] + p[:1]):                          # rings from the middle outwards, so that the picture of the slabs lies straight
        q = np.array([a*[.6, .6, 1], b*[.6, .6, 1], b, a]); q = q if np.cross(q[1] - q[0], q[2] - q[0])[2] > 0 else q[::-1]; cw.plate(q, UP, 'Deck', DECK, uv=q[:, :2]/4.8)
    for k in range(0, 8, 2):                                    # the slivers beside the ends of the low walls
        for m, c in ((1, k + 1), (-1, k - 1)): t = [out(np.array([m*X_B, y, S.DECK]), k) for y in (S.TOP_Y - .5, S.TOP_Y)] + [out(np.array([0, PEAK[0]*2**.5, S.DECK]), c)]; cw.plate(t if np.cross(t[1] - t[0], t[2] - t[0])[2] > 0 else t[::-1], UP, 'Deck', DECK, uv=np.array(t)[:, :2]/4.8)
    # the machine pit with dark louvres on the corner towards the open sea
    g = lambda x, y, z: out(np.array([x, y, z], float), 3); e, o = g(1, 0, 0), g(0, 1, 0)
    for x in np.arange(-6.5, 6.6, .5): cw.strip([g(x, 67.6, S.DECK + .4), g(x, 72.4, S.DECK + .4)], [e]*2, [UP]*2, ((-.04, .04), (-.35, .30)), mat='Dark', tone=(.05, .052, .058))
    for h, (a, b) in enumerate((((-6.8, 67.4), (6.8, 67.4)), ((6.8, 67.4), (6.8, 72.6)), ((6.8, 72.6), (-6.8, 72.6)), ((-6.8, 72.6), (-6.8, 67.4)))): t = unit(np.array(g(*b, 0)) - g(*a, 0)); cw.strip([g(*a, S.DECK), g(*b, S.DECK)], [np.cross(UP, t)]*2, [UP]*2, ((-.1, .1), (-.05, .85 + .003*(h % 2))), mat='Zinc', tone=ZINC)


def parasols():
    """The red sun roofs of the restaurants on the side of the open bay, in two rows of pairs and a long row behind them."""
    g = lambda x, y, z: out(np.array([x, y, z], float), 2); r = cw.rng; w = 1.80; E, O = g(1, 0, 0), g(0, 1, 0)
    for x0, n, ys in ((-31.4, 6, (72.6, 76.4)), (2.4, 8, (72.6, 76.4)), (1.5, 11, (81.2,))):
        for y in ys:
            for i in range(n):
                x = x0 + 3.76*(i + .5); z = 2.75 + r.normal(0, .03); t = np.array([.33, .020, .018])*r.uniform(.8, 1.15); c = [g(x + a*w, y + b*w, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; p = g(x, y, z + .62 + r.normal(0, .03))
                for a, b in zip(c, c[1:] + c[:1]): m = (a + b)/2 - p; _tri(a, b, p, UP, 'Dark', t); _tri(a, b, p - UP*.04, -UP, 'Dark', t*.6); q = [a, b, b - UP*.24, a - UP*.24]; _quad(q, m*[1, 1, 0], 'Dark', t*.92); _quad([v - unit(m*[1, 1, 0])*.006 for v in q], -m*[1, 1, 0], 'Dark', t*.6)
                cw.strip([g(x, y, -3.2), p - UP*.05], [E]*2, [O]*2, ((-.035, .035), (-.035, .035)), mat='Frame', tone=(.30, .30, .30), caps=False)


def build():
    for k in range(0, 8, 2): side(k); corner(k)
    terrace(); parasols()
