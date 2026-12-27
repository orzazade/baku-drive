"""The carpet: silver and bronze plates on the roll, gold at its ends, on its inner side and underneath, the gold ribs along every cut edge, and the glass walls."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit, strip
from lattice import Face

GOLD, BROWN, DARK, PALE = (.48, .295, .098), (.115, .072, .040), (.024, .036, .041), (.60, .61, .60)
F, H, L, T = shape.FIELD, shape.HIGH, shape.LONG, shape.THICK


def plates(sheet, X, S, mat, tone, depth=0., even=.06, tilt=.0040, gap=.0045, carpet=False, sub=4):
    """Plates on the sheet between the marks X and S, bent with it, with open joints and a rim. depth 0: outer skin, THICK: inner side."""
    r = cw.rng; X, S = np.asarray(X, float), np.asarray(S, float); i, j = [v.ravel() for v in np.meshgrid(np.arange(len(X) - 1), np.arange(len(S) - 1))]; n = len(i); sg = -1. if depth else 1.
    def point(x, s, lift=0.): y, z, a, b = sheet.at(s, depth); return np.stack([x, y + sg*a*lift, z + sg*b*lift], -1), np.stack([0*x, sg*a, sg*b], -1)
    x0, x1, s0, s1 = X[i] + gap, X[i + 1] - gap, S[j] + gap, S[j + 1] - gap; m = sub + 1; t = np.linspace(0, 1, m)[None]; s = np.repeat((s0[:, None] + (s1 - s0)[:, None]*t)[:, :, None], 2, 2); x = np.repeat(np.stack([x0, x1], 1)[:, None], m, 1)
    k = r.normal(size=(n, 4)); du, dv = x - (x0 + x1)[:, None, None]/2, s - (s0 + s1)[:, None, None]/2; low = -(k[:, 0, None, None]*du + k[:, 1, None, None]*dv)*tilt; P, N = point(x, s, low - .0015); side = np.array([1., 0, 0]); along = np.cross(N, side)*-1
    N = unit(N + tilt*(k[:, 0, None, None, None]*side + k[:, 1, None, None, None]*along*0)); uv = np.stack([(x + L)/F, s/H], -1) if carpet else np.stack([x, s], -1)/2.4 + r.random((n, 1, 1, 2)); c = np.clip(np.asarray(tone, float)*(1 + even*k[:, 2:3])*np.stack([1 + .012*k[:, 3], np.ones(n), 1 - .012*k[:, 3]], 1), 0, 1)
    q = np.arange(n)[:, None]*2*m; a = np.arange(sub)[None]*2; Q = [np.stack([q + a, q + a + 1, q + a + 3], 2).reshape(-1, 3), np.stack([q + a, q + a + 3, q + a + 2], 2).reshape(-1, 3)]; cw.lay(mat, P.reshape(-1, 3), N.reshape(-1, 3), np.concatenate(Q), uv.reshape(-1, 2), np.repeat(c, 2*m, 0))
    ring = [(0, 0), (0, 1)] + [(e, 1) for e in range(1, m)] + [(sub, 0)] + [(e, 0) for e in range(sub - 1, 0, -1)]; R = np.stack([P[:, e, w] for e, w in ring], 1); UV = np.stack([uv[:, e, w] for e, w in ring], 1); D = np.stack([point(x, s, np.minimum(low - .03, -.034))[0][:, e, w] for e, w in ring], 1); R2, D2, U2 = np.roll(R, -1, 1), np.roll(D, -1, 1), np.roll(UV, -1, 1)
    V = np.stack([R, D, D2, R2], 2).reshape(-1, 4, 3); g = unit(np.cross(V[:, 2] - V[:, 0], V[:, 3] - V[:, 1])); mid = np.repeat(P.mean((1, 2)), len(ring), 0); g = np.where(((V.mean(1) - mid)*g).sum(1)[:, None] < 0, -g, g); cw.lay(mat, V.reshape(-1, 3), np.repeat(g, 4, 0), mason.quads(len(V)), np.stack([UV, UV, U2, U2], 2).reshape(-1, 2), np.repeat(c*.55, 4*len(ring), 0))
    e = np.arange(S[0], S[-1] + .3, .42).clip(S[0], S[-1]); xs = np.linspace(X[0], X[-1], max(2, round((X[-1] - X[0])/8) + 1)); xx, ss = np.meshgrid(xs, np.unique(e)); G, W = point(xx, ss, -.022); lt.sheet(G, W)


def marks(a, b, step): return np.linspace(a, b, max(1, round((b - a)/step)) + 1)


def carpet():
    """The fields: 31 along the roll, eleven and a bit round it; 3 x 3 plates each."""
    M, X = shape.M, np.linspace(-L, L, 3*shape.FIELDS + 1); g = .06          # half the groove
    lo, hi = shape.UNDER, shape.BACK; third = H/3; seams = (0., shape.SEAM2); down = -np.arange(1, 40)*third; down = down[down > lo + .12]; up = np.arange(1, 90)*third; up = up[up < hi - .12]; b = shape.SEAM2; lower, upper = np.concatenate([[g], up[up < b - .1], [b - g]]), np.concatenate([[b + g], up[up > b + .1], [hi]])
    plates(M, X, np.concatenate([[lo], down[::-1], [-g]]), 'Carpet', (1., 1., 1.), carpet=True); [plates(M, X, q, 'Carpet', (1., 1., 1.), carpet=True) for q in (lower, upper)]
    for end, S in (('A', shape.A), ('B', shape.B)):          # the gold ends, the groove runs on into them
        x = (-shape.END + .02, -L) if end == 'A' else (L, shape.END - .02); X = marks(*x, 1.0)
        plates(S, X, np.concatenate([marks(S.lip + .004, lo, 1.25)[:-1], np.concatenate([[lo], down[::-1], [-g]])]), 'Gold', GOLD, even=.03); [plates(S, X, q, 'Gold', GOLD, even=.03) for q in (lower, upper)]
    for s0 in seams: groove(s0, g)


def groove(s0, g):
    """A dark trough along the roll, between two rows of fields."""
    e, w = shape.END - .55, .30          # the groove: a dark trough
    xs = np.linspace(-e, e, 61); v = g - .006; s = s0 + np.array([-g - .02, -v, -v, v, v, g + .02])          # its walls keep 6 mm off the rims of the plates
    d = np.array([.030, .028, w, w, .028, .030])
    for i in range(5): y0, z0, _, _ = shape.M.at(s[i], d[i]); y1, z1, a, b = shape.M.at(s[i + 1], d[i + 1]); lt.sheet(np.stack([np.stack([xs, np.full(61, y0), np.full(61, z0)], 1), np.stack([xs, np.full(61, y1), np.full(61, z1)], 1)]), [(0, a, b), (0, a, b), (0, a, b), (0, a, b), (0, a, b)][i] if i in (0, 2, 4) else (0, -b if i == 1 else b, a if i == 1 else -a))
    for x, q in ((-e, 1.), (e, -1.)): P = [shape.M.at(u, v)[:2] for u, v in ((s0 - g, .0), (s0 + g, .0), (s0 + g, w), (s0 - g, w))]; cw.lay('Dark', [(x, *p) for p in P], [(q, 0, 0)]*4, mason.quads(1), np.zeros((4, 2)), (.02, .02, .02)); y0, y1 = (x, -shape.END + .02) if x < 0 else (x, shape.END - .02); a, b = min(y0, y1), max(y0, y1); plates(shape.M, [a, b], [s0 - g, s0 + g], 'Gold', GOLD, even=0.)


def flaps():
    """Where the sheet runs out: brown plates below, on top gold with a field of carpet in it."""
    for end, S in (('A', shape.A), ('B', shape.B)):
        x0, x1 = shape.SIDE[end]; tip = S.tip - .02; g0, g1 = x0 + .02, x1 - .02; plates(S, marks(g0, g1, 1.24), marks(shape.BACK, tip, 1.3), 'Gold', BROWN, even=.05)
        a = S.find(shape.GLASS, 40., 200.); inner = a - .4; edge = 1.45; X = np.linspace(-L, L, 3*shape.FIELDS + 1); X = X[(X > x0 + edge) & (X < x1 - edge)]; s1 = tip - edge; row = np.arange(0, 40)*H/3; row = s1 - row; row = row[row > inner][::-1]
        plates(S, X, row, 'Carpet', (.93, .93, .94), T, carpet=True); plates(S, marks(g0, X[0], 1.3), row, 'Gold', GOLD, T); plates(S, marks(X[-1], g1, 1.3), row, 'Gold', GOLD, T)
        Xs = np.concatenate([marks(g0, X[0], 1.3)[:-1], X, marks(X[-1], g1, 1.3)[1:]]); plates(S, Xs, [row[-1], tip], 'Gold', GOLD, T); plates(S, Xs, [inner, row[0]], 'Gold', GOLD, T)


def inside():
    """The gold inner side at both ends, from the cut to the glass."""
    for end, S in (('A', shape.A), ('B', shape.B)):
        a = S.find(shape.GLASS, 40., 200.) - .4; x = (-shape.END + .02, -shape.WALL + .10) if end == 'A' else (shape.WALL - .10, shape.END - .02); plates(S, marks(*x, 1.2), marks(S.lip + .004, a, 1.25), 'Gold', GOLD, T, even=.03)
        o = -1. if end == 'A' else 1.; y, z, a, b = S.at(np.array([S.lip, S.lip]), np.array([0., T])); X = np.array([o*(shape.WALL - .3), o*(shape.END - .615)]); lt.sheet(np.stack([np.stack([X, np.full(2, y[k]), np.full(2, z[k])], 1) for k in (0, 1)]), (0, -1., 0), 'Gold', np.array(GOLD)*.8)          # the end of the lip


def ribs():
    """Six gold ribs along every cut edge, with dark gaps: round the roll, along the flap, round its corners and back."""
    for end, S in (('A', shape.A), ('B', shape.B)):
        o = -1. if end == 'A' else 1.; near, far = o*(shape.END - .02), (shape.SIDE[end][1] - .02 if end == 'A' else shape.SIDE[end][0] + .02); back = S.find(shape.GLASS, 40., 200.) + .35; s = np.arange(S.lip, S.tip - .85, .45); c = .62
        s1 = np.concatenate([s, [S.tip - c - .02, S.tip - .02]]); w = far - near; q = np.sign(w); xs = np.concatenate([[near, near + q*c], np.linspace(near + q*c, far - q*c, 12)[1:-1], [far - q*c, far]]); s2 = np.concatenate([[S.tip - .02, S.tip - .02 - c], np.arange(S.tip - .86, back, -.45), [back]])
        x = np.concatenate([np.full(len(s1), near), xs[1:], np.full(len(s2) - 1, far)]); s = np.concatenate([s1, np.full(len(xs) - 1, S.tip - .02), s2[1:]]); y, z, a, b = S.at(s); n = np.stack([0*a, a, b], 1); t = np.stack([0*a, -b, a], 1)          # t: on along the sheet, out over its edge
        e = np.concatenate([np.tile([o, 0, 0.], (len(s1) - 1, 1)), t[len(s1) - 1:len(s1) + len(xs) - 1], np.tile([-o, 0, 0.], (len(s2) - 1, 1))]); k = len(s1) - 1; e[k] = unit(np.array([o, 0, 0.]) + t[k]); k += len(xs) - 1; e[k] = unit(np.array([-o, 0, 0.]) + t[k]); P = np.stack([x, y, z], 1)
        lt.band(P, e, n, [(-.60, -T + .03), (-.27, -T + .03), (-.27, -.03), (-.60, -.03)], None, 0., 'Dark', DARK)
        for i in range(6): m = -.055 - i*(T - .11)/5; lt.band(P, e, n, [(-.34, m - .026), (.030, m - .026), (.030, m + .026), (-.34, m + .026)], 5.55, .010, 'Rib', np.array(GOLD)*[1.12, 1.16, 1.35], .02)


# --- glass ------------------------------------------------------------------------------------------------------------------------------------------------------
def cut(poly, a, b, side):
    """The part of a flat outline on one side of the line through a and b."""
    d = lambda p: side*((b[0] - a[0])*(p[1] - a[1]) - (b[1] - a[1])*(p[0] - a[0])); out = []
    for p, q in zip(poly, np.roll(poly, -1, 0)):
        u, v = d(p), d(q)
        if u >= 0: out.append(p)
        if u*v < 0: out.append(p + (q - p)*u/(u - v))
    return np.array(out)


def chord(poly, a, b):
    """The piece of the line a, b inside the outline (from, to along the line, one for the length a to b)."""
    d = b - a; hit = []
    for p, q in zip(poly, np.roll(poly, -1, 0)):
        e = q - p; k = d[0]*e[1] - d[1]*e[0]
        if abs(k) < 1e-12: continue
        t, u = ((p[0] - a[0])*e[1] - (p[1] - a[1])*e[0])/k, ((p[0] - a[0])*d[1] - (p[1] - a[1])*d[0])/k
        if -1e-9 <= u <= 1 + 1e-9: hit.append(t)
    return (min(hit), max(hit)) if len(hit) > 1 else (0, 0)


def ends():
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    tess = lambda p: [tuple(f) for f in tessellate_polygon([[Vector((*q, 0.)) for q in p]])]; r = cw.rng
    for end, S in (('A', shape.A), ('B', shape.B)):
        o = -1. if end == 'A' else 1.; x = o*shape.WALL; put = lambda p, d=0.: np.column_stack([np.full(len(p), x + o*d), p]); out = (o, 0, 0.)
        a = S.find(shape.GLASS, 40., 200.); y, z, _, _ = S.at(np.arange(S.lip, a, .5), T - .03); roll = np.stack([y, z], 1); back = int(np.argmax((roll[:, 1] < roll[0, 1]) & (roll[:, 0] < -22.))); u, v = roll[back - 1], roll[back]; w = u + (v - u)*(u[1] - roll[0, 1])/(u[1] - v[1]); top = np.concatenate([roll[:back], [w]])          # w: level with the end of the lip, on the far side
        y, z, _, _ = S.at(np.arange(S.lip, shape.UNDER, .5), -.03 + .06); under = np.stack([y, z], 1); low = np.concatenate([[w], roll[back:], [[shape.GLASS + .12, roll[-1, 1]], [shape.GLASS + .12, 8.2]], under[::-1], roll[:1]]); bars = [(roll[0], w)]
        for region, lines in ((top, shape.BARS), (low, shape.LOW)):
            C = [region]
            for p, q in lines:
                p, q = np.array(p), np.array(q); new = []
                for c in C:
                    t0, t1 = chord(c, p, q); both = max(0., min(t1, 1.) - max(t0, 0.)); l = np.linalg.norm(q - p)
                    if (t1 - t0)*l > .35 and both > .72*(t1 - t0): new += [v for v in (cut(c, p, q, 1), cut(c, p, q, -1)) if len(v) > 2]; bars.append((p + (q - p)*t0, p + (q - p)*t1))
                    else: new.append(c)
                C = new
            for c in C:          # one pane each, a little askew, a dark room painted behind it
                c = c[np.hypot(*(c - np.roll(c, 1, 0)).T) > 1e-6]; m = c.mean(0); k = r.normal(size=5); lean = .0015*((c - m)@k[:2]); P = put(c); P[:, 0] += lean*o; n = unit(np.array([o, -.0015*k[0], -.0015*k[1]])); bow = (c - m)*.0012; N = unit(n + np.column_stack([0*bow[:, 0], bow])); e = np.ptp(c, 0); cell = r.integers(0, 24); uv = (np.array([cell % 8, cell//8]) + .04 + .92*(c - c.min(0))/np.maximum(e, 1e-6))/[8, 4]; cw.lay('Glass', P, N, tess(c), uv, np.clip(np.array([.36, .50, .51])*(1 + .05*k[2]), 0, 1))
            cw.lay('Dark', put(region, -.06), [out]*len(region), tess(region), np.zeros((len(region), 2)), (.012, .015, .015))
        for i, (p, q) in enumerate(bars): v = unit(q - p); g = np.array([0, -v[1], v[0]]); strip(put(np.array([p, q])), [g]*2, [out]*2, ((-.045, .045), (-.05, .11 - .0015*i)), tone=PALE)
        lip = (S.lip + .1, shape.UNDER + .2); rim = lambda s, d: np.stack([np.full(len(s), x), *S.at(s, d)[:2]], 1)
        s = np.arange(S.lip + .02, a, .45); _, _, u, w = S.at(s); strip(rim(s, T - .0), np.stack([0*u, -u, -w], 1), [out]*len(s), ((-.02, .10), (-.05, .09)), tone=PALE)          # the frame round the pane
        s = np.arange(S.lip + .02, shape.UNDER + .1, .45); _, _, u, w = S.at(s); strip(rim(s, 0.), np.stack([0*u, u, w], 1), [out]*len(s), ((-.02, .10), (-.05, .09)), tone=PALE); y, z, _, _ = S.at(np.array([S.lip]*2), np.array([0., T])); strip([(x, y[0] - .0, z[0] - .1), (x, y[1], z[1] + .1)], [(0, 1., 0)]*2, [out]*2, ((-.08, .02), (-.05, .09)), tone=PALE)
        foot = S.at(np.array([a]), T)[1][0]; strip([(x + o*.10, -11.28, 7.80), (x + o*.10, -12.45, foot - .05)], [(0, 1., 0)]*2, [out]*2, ((-.19, .19), (-.12, .16)), tone=PALE); strip([(x - o*.02, shape.GLASS + .02, foot - .05), (x - o*.02, shape.GLASS + .02, 8.32)], [(0, 1., 0)]*2, [out]*2, ((-.17, .17), (-.17, .17)), tone=PALE)          # the slanted post and the one in the corner


def side():
    """The long glass wall under the roll and the strip window in the groove."""
    g = shape.GLASS; y, top, _, _ = shape.M.at(shape.UNDER); lo = 3.9; f = Face(lambda a, b: np.stack([a, np.full(np.shape(a), g), b], -1), (0, 1., 0)); W = shape.WALL - .14; X = np.linspace(-L, L, 3*shape.FIELDS + 1); X = np.concatenate([[-W], X, [W]]); b0, b1 = np.array([lo, 7.35]), np.array([7.35, top + .06])
    lt.panes(f, X, b0, b1, kind='room', tone=(.45, .72, 1.), tilt=.0014, bow=.0028, even=.03); lt.uprights(f, X, b0, b1, .06, .09, .1, tone=PALE); lt.ledges(f, X, [7.35], .06, .07, .1, tone=PALE); lt.sheet(np.stack([np.stack([np.linspace(-W, W, 30), np.full(30, g - .13), np.full(30, z)], 1) for z in np.linspace(lo, top + .2, 3)]), (0, 1., 0))
    x0, x1, z0, z1, y = -11.30, 11.14, 13.62, 14.78, -3.98; f = Face(lambda a, b: np.stack([a, np.full(np.shape(a), y), b], -1), (0, 1., 0)); X = np.linspace(x0 + .32, x1 - .32, 9); lt.panes(f, X, [z0 + .26], [z1 - .24], kind='room', tone=(.42, .56, .72), tilt=.001); lt.uprights(f, X, [z0 + .26], [z1 - .24], .035, .03, .06, tone=(.05, .055, .06)); lt.sheet(np.stack([np.stack([np.array([x0 + .2, x1 - .2]), np.full(2, y - .05), np.full(2, z)], 1) for z in (z0 + .1, z1 - .1)]), (0, 1., 0))
    for a, b, c, d in ((x0, x1, z0, z0 + .28), (x0, x1, z1 - .26, z1), (x0, x0 + .34, z0 + .28, z1 - .26), (x1 - .34, x1, z0 + .28, z1 - .26)): box(a, b, -5.9, y + .16, c, d, 'Plate', (.15, .155, .16))


def box(x0, x1, y0, y1, z0, z1, mat, tone, size=2.4, faces='xXyYzZ'):
    """A plain closed block."""
    c = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], float); r = cw.rng.random(2)
    for k, q, n, w in (('y', (0, 1, 5, 4), (0, -1, 0), (0, 2)), ('X', (1, 2, 6, 5), (1, 0, 0), (1, 2)), ('Y', (2, 3, 7, 6), (0, 1, 0), (0, 2)), ('x', (3, 0, 4, 7), (-1, 0, 0), (1, 2)), ('Z', (4, 5, 6, 7), (0, 0, 1), (0, 1)), ('z', (3, 2, 1, 0), (0, 0, -1), (0, 1))):
        if k in faces: P = c[list(q)]; cw.lay(mat, P, [n]*4, mason.quads(1), P[:, w]/size + r, tone)


def build(): carpet(); flaps(); inside(); ribs(); ends(); side()
