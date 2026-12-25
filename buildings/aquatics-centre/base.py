"""Terrace and ground floor: the round slab on columns, the stone wall set back under it, the white stairs and long ramps on both sides with the way in under them, glass rails,
the letters A and B, and the hull for cars."""
import numpy as np
import shape as sh, ring, way, mason
import curtain as cw
from curtain import lay, unit
from mason import quads
from skin import sheet, plates, turned, strips, FRAME, BAR, DARK, PLATE

WHITE, CREAM = np.array([.63, .60, .545]), np.array([.64, .575, .47]); CLAY = np.array([.385, .265, .185]); TILE = np.array([.40, .385, .355]); STEP = np.array([.46, .45, .42]); RAIL = np.array([.25, .275, .272]); POST = np.array([.36, .33, .29]); BLUE = np.array([.012, .055, .32])
F, DEEP = sh.FLOOR, -3.
# glazed parts of the ground floor, from x to x on both long sides; the rest is stone. Between them grey doors.
OPEN = (-65., -52.), (-40., -31.), (-6., 10.), (27., 38.5), (57., 66.); DOORS = -72., -46., -24., 17.5, 47., 72.


def ring_pts(o, s, prof): return np.stack([o.at(s, z, d) for d, z in prof], 1)


def terrace():
    r = cw.rng; T = sh.terrace; n = 206; s = np.linspace(0, T.long, n + 1); t = T.angle(s); t[-1] = 1.5*np.pi; G = np.column_stack([(sh.GLASS[0] - .5)*np.cos(t), (sh.GLASS[1] - .5)*np.sin(t), 0*t + F]); E = T.at(s, F, -.30); k = np.linspace(0, 1, 6)[None, :, None]
    P = G[:, None]*(1 - k) + E[:, None]*k; sheet('HeroPave', P, [0, 0, 1.], TILE*(1 + .02*r.normal(size=(n, 5, 1))), uv=P[..., :2]/3.)
    o = T.out(s[:-1] + T.long/n/2)[:, None]; up = np.array([0, 0, 1.])
    sheet('HeroPlate', ring_pts(T, s, ((-.30, F - .02), (-.30, F + .05), (.0, F + .05))), up - .2*o, PLATE*1.25, 2.4)
    P = ring_pts(T, s, ((0., F + .05), (0., F - .42))); plates('HeroPlate', P, o, PLATE*1.2, .03, .006, 2.4); sheet('HeroPlate', P - .02*np.concatenate([o, o[:1]])*[1, 1, 0], o, DARK, 2.4)
    prof = ((.0, F - .42), (-1.1, F - .42), (-1.1, 4.0), (-2.9, 4.0), (-2.9, 4.30)); dirs = [-up, o, -up, -o]
    for a, b, e in zip(prof[:-1], prof[1:], dirs): sheet('HeroWhite', ring_pts(T, s, (a, b)), e, CREAM, 3.)
    I = np.column_stack([(sh.WALL[0] - .3)*np.cos(t), (sh.WALL[1] - .3)*np.sin(t), 0*t + 4.30]); sheet('HeroWhite', np.stack([I, T.at(s, 4.30, -2.9)], 1), -up, CREAM*.97, 3.)
    # columns every 15 m, some in pairs, and lamps let into the ceiling between them
    m = 33; S = (np.arange(m) + .5)*T.long/m; S = np.concatenate([S - .85*(np.arange(m) % 4 == 1), (S + .85)[np.arange(m) % 4 == 1]]); p = T.at(S, 0., -2.0); keep = ~gap(p[:, 0], 1.); p = p[keep]
    ring.tubes(p + [0, 0, DEEP], p + [0, 0, 4.02], .5, 'HeroWhite', WHITE, 28, False); ring.tubes(p + [0, 0, DEEP], p + [0, 0, .11], .63, 'HeroWhite', WHITE*.92, 28)
    q = T.at((np.arange(124) + .5)*T.long/124, 4.30, -5.4); q = q[~gap(q[:, 0], 1.)]; ring.tubes(q - [0, 0, .015], q + [0, 0, .05], .13, 'HeroLamp', [.95, .88, .72], 12)


def gap(x, d=0.): a, b = sh.WAY_IN; return (x > a - d) & (x < b + d)


def ground_floor():
    """Clay-coloured slabs in straight rows, dark glass in the open parts, grey steel doors."""
    w, r = sh.wall, cw.rng; H = .5375; W = 1.15; o0 = np.linspace(0, w.long, 361); sheet('HeroClay', w.at(o0[:, None], np.array([DEEP, -.02])[None], 0.), w.out(o0[:-1] + .6)[:, None], CLAY*.7, 3.); sheet('HeroClay', w.at(o0[:, None], np.array([-.05, 4.33])[None], -.05), w.out(o0[:-1] + .6)[:, None], DARK, 3.)
    marks = []
    for back in (0, 1):
        for a, b in OPEN: marks.append(tuple(sorted((float(w.of(a, bool(back))), float(w.of(b, bool(back))))))) if not (a < 0 < b and not back) else marks.append((float(w.of(a)) - w.long, float(w.of(b))))
    half = w.long/2; ends = [(w.long*.25 - 11., w.long*.25 + 11.), (w.long*.75 - 11., w.long*.75 + 11.)]; marks = sorted(marks + ends); x = marks[0][0]
    stone = []
    for (a, b), (c, _) in zip(marks, marks[1:] + [(marks[0][0] + w.long, 0)]): stone.append((b, c)); glazed(w, a, b)
    door = [float(w.of(x, bool(k))) for x in DOORS for k in (0, 1)]
    for a, b in stone:
        n = max(1, int(round((b - a)/W))); s = np.linspace(a, b, n + 1); z = np.arange(9)*H; hit = [int(np.argmin(np.abs(s[:-1] + W/2 - d))) for q in door for d in (q, q - w.long) if a + 1 < d < b - 1]; P = w.at(s[:, None], z[None]); o = w.out(s[:-1] + .5)[:, None]; tone = CLAY*(1 + .035*r.normal(size=(n, 8, 1)))*(1 + .03*r.normal(size=(n, 1, 1)))
        for i0, i1 in runs(n, hit): plates('HeroClay', P[i0:i1 + 1], o[i0:i1], tone[i0:i1], .02, .006, 1.2)
        for i in hit: plates('HeroClay', P[i:i + 2, 4:], o[i:i + 1], tone[i:i + 1, 4:], .02, .006, 1.2); way.boxes(w, s[i] + .06, s[i + 1] - .06, -.1, 4*H - .03, -.06, -.01, 'HeroPlate', PLATE*.75, 0., 2.4); way.boxes(w, np.array([s[i] + .01, s[i + 1] - .07, s[i] + .01]), np.array([s[i] + .07, s[i + 1] - .01, s[i + 1] - .01]), np.array([-.1, -.1, 4*H - .06]), np.array([4*H - .06, 4*H - .06, 4*H - .01]), -.06, .02, 'HeroFrame', FRAME); way.boxes(w, s[i + 1] - .28, s[i + 1] - .16, .98, 1.03, -.02, .05, 'HeroFrame', FRAME*2)


def runs(n, hit):
    k = [-1] + sorted(set(hit)) + [n]; return [(a + 1, b) for a, b in zip(k[:-1], k[1:]) if b > a + 1]


def glazed(w, a, b):
    m = max(2, int(round((b - a)/1.06))); q = np.linspace(a, b, m + 1); r = cw.rng; mid = m//2; door = np.zeros(m, bool); door[mid - 1:mid + 1] = True
    if m > 13: door[mid - 5:mid - 3] = door[mid + 3:mid + 5] = True
    for z0, z1 in ((-.1, 2.86), (2.86, 4.33)): way.boxes(w, q[:-1], q[1:], z0, z1, -.30, -.12, 'HeroGlass', np.where(door[:, None] & (z0 < 0), 1.1, .8)*np.ones(3), .08, 60., own=False)
    way.boxes(w, q - .032, q + .032, -.1, 4.33, -.2, -.02, 'HeroFrame', FRAME*1.15); way.boxes(w, q[:-1], q[1:], 2.83, 2.90, -.2, -.03, 'HeroFrame', FRAME*1.15); way.boxes(w, q[:-1], q[1:], -.1, .09, -.2, -.03, 'HeroFrame', FRAME*1.1); way.boxes(w, q[:-1], q[1:], 4.24, 4.33, -.2, -.03, 'HeroFrame', FRAME*1.1)
    e, f = q[:-1][door], q[1:][door]; y = np.full(len(e), .09)
    for x0, x1 in ((e + .032, e + .12), (f - .12, f - .032)): way.boxes(w, x0, x1, y, 2.25, -.16, -.04, 'HeroFrame', FRAME*1.7)
    way.boxes(w, e + .032, f - .032, 2.25, 2.36, -.16, -.04, 'HeroFrame', FRAME*1.7)
    s = np.where(np.arange(len(e)) % 2 == 0, f - .2, e + .2); ring.tubes(w.at(s, .75, .02), w.at(s, 1.65, .02), .018, 'HeroFrame', FRAME*2.2, 6)


def y_in(x): return -np.sqrt(1 - (np.asarray(x, float)/sh.TERRACE[0])**2)*sh.TERRACE[1]
def y_out(x): return -np.sqrt(1 - (np.asarray(x, float)/sh.STAIR[0])**2)*sh.STAIR[1]
X0, X1, THICK = -74., 23.2, .34; HOLE2 = (-19.6, -16.1), 2.05


def stairs(back):
    """One side: two short flights to the north-east, one flight and a long ramp to the south-west, the landing between them over the way in."""
    r = cw.rng; m = np.array([1, -1 if back else 1, 1.]); put = lambda mat, P, o, c, size=3., **k: sheet(mat, turned(P, back), np.asarray(o, float)*m, c, size, **k)
    (a, b), top = sh.WAY_IN, sh.WAY_IN_TOP; (a2, b2), top2 = HOLE2; bx = np.unique(np.round(np.concatenate([np.arange(X0, X1, 1.2), sh.PARAPET[:, 0], [a, b, a2, b2, X1]]), 3)); bx = bx[(bx >= X0) & (bx <= X1)]
    rows = lambda x, y, z0, z1, k=4: np.stack([np.column_stack([x, y, z0 + (z1 - z0)*f]) for f in np.linspace(0, 1, k)], 1)
    for off, look in ((0., -1.), (THICK, 1.)):          # outer wall, its outer and its inner face; then the same on the side of the terrace
        for edge_, sign in ((y_out, 1.), (y_in, -1.)):
            y = edge_(bx) + sign*(off + (.0 if sign > 0 else .02)); z = sh.parapet(bx) - .004
            for i0, i1, hole in cuts(bx, ((a, b, top), (a2, b2, top2 if sign > 0 else 0))):
                x = bx[i0:i1 + 1]; put('HeroWhite', rows(x, y[i0:i1 + 1], np.full(len(x), hole if hole else DEEP), z[i0:i1 + 1]), [0, look*sign, 0], WHITE, smooth=True)
    for edge_, sign in ((y_out, 1.), (y_in, -1.)):
        y = edge_(bx) + (.0 if sign > 0 else -.02); z = sh.parapet(bx) - .004; put('HeroWhite', np.stack([np.column_stack([bx, y, z]), np.column_stack([bx, y + sign*THICK, z])], 1), [0, 0, 1.], WHITE*.97)
        for x, g in ((X0, -1.), (X1, 1.)): p = float(edge_(x)) + (.0 if sign > 0 else -.02); h = float(sh.parapet(x)); put('HeroWhite', np.array([[[x, p, DEEP], [x, p, h]], [[x, p + sign*THICK, DEEP], [x, p + sign*THICK, h]]]), [g, 0, 0], WHITE)
    yi, yo = lambda x: y_in(x) - THICK - .01, lambda x: y_out(x) + THICK - .01
    def flat(x0, x1, z0, z1, mat='HeroPave', tone=STEP, k=8):
        x = np.linspace(x0, x1, max(1, int(abs(x1 - x0)/2)) + 1); f = np.linspace(0, 1, k); P = np.stack([np.stack([x + 0*x, yo(x) + (yi(x) - yo(x))*q, z0 + (z1 - z0)*(x - x0)/(x1 - x0)], 1) for q in f], 1); put(mat, P, [0, 0, 1.], tone, uv=P[..., :2]/3.)
    flat(-4.9, 9.3, F, F, tone=TILE); flat(12.1, 14.7, 3.13, 3.13); flat(X0, -9.1, .0, 2.95); x = np.array([-4.9, 9.3])
    P = np.stack([np.column_stack([q := np.linspace(-4.9, 9.3, 9), yi(q), 0*q + F]), np.column_stack([q, y_in(q) + .29, 0*q + F])], 1); put('HeroPave', P, [0, 0, 1.], TILE, uv=P[..., :2]/3.)
    for x0, x1, z0, z1 in ((9.3, 12.1, F, 3.13), (14.7, 22.4, 3.13, 0.), (-4.9, -9.1, F, 2.95)):
        n = int(round((z0 - z1)/.166)); g = np.sign(x1 - x0); t = np.linspace(x0, x1, n + 1)[:-1] if False else x0 + (x1 - x0)*np.arange(n)/n; z = z0 - (z0 - z1)*np.arange(n + 1)/n; d = abs(x1 - x0)/n
        for i in range(n):
            u0, u1 = t[i], t[i] + g*d; lo = z[i + 1]
            P = np.array([[[u0, yo(u0), z[i]], [u0, yi(u0), z[i]]], [[u0, yo(u0), lo], [u0, yi(u0), lo]]]); put('HeroPave', P, [g, 0, 0], STEP*.86, uv=P[..., 1:]/3.)
            P = np.array([[[u0, yo(u0), lo], [u0, yi(u0), lo]], [[u1, yo(u1), lo], [u1, yi(u1), lo]]]); put('HeroPave', P, [0, 0, 1.], STEP*(1 + .02*r.normal()), uv=P[..., :2]/3.)
    # the way through: sides and ceiling; the small gate under the ramp
    for x, g in ((a, 1.), (b, -1.)): k = np.linspace(0, 1, 6); y = y_out(x) + (y_in(x) - y_out(x))*k; put('HeroWhite', rows(0*k + x, y, 0*k + DEEP, 0*k + top), [g, 0, 0], WHITE)
    q = np.linspace(a, b, 9); put('HeroWhite', np.stack([np.column_stack([q, y_out(q)*(1 - k) + y_in(q)*k, 0*q + top]) for k in np.linspace(0, 1, 6)], 1), [0, 0, -1.], CREAM)
    p = np.array([[x, y_out(x) + d, top] for d in (3., 8.) for x in (-1., 2.3, 5.6)]); ring.tubes(turned(p - [0, 0, .015], back), turned(p + [0, 0, .05], back), .16, 'HeroLamp', [.95, .88, .72], 14)
    for x, g in ((a2, 1.), (b2, -1.)): put('HeroWhite', np.array([[[x, y_out(x), DEEP], [x, y_out(x), top2]], [[x, y_out(x) + 2.6, DEEP], [x, y_out(x) + 2.6, top2]]]), [g, 0, 0], WHITE*.9)
    q = np.array([a2, b2]); put('HeroWhite', np.stack([np.column_stack([q, y_out(q) + d, 0*q + top2]) for d in (0, 2.6)], 1), [0, 0, -1.], CREAM*.9); put('HeroPlate', np.stack([np.column_stack([q, y_out(q) + 2.58, 0*q + h]) for h in (DEEP, top2 + .01)], 1), [0, -1., 0], PLATE*.7, 2.4)


def cuts(x, holes):
    """Runs of the marks x between and over the holes: from, to, foot of the wall there (0: down into the ground)."""
    e = [(0, 0)] + sorted((int(np.argmin(np.abs(x - v))), h) for a, b, t in holes if t for v, h in ((a, t), (b, 0))) + [(len(x) - 1, 0)]; return [(i, j, h) for (i, h), (j, _) in zip(e[:-1], e[1:]) if j > i]


def rail(p, z, closed=False):
    """Panes of glass between pairs of flat posts on the line p (n, 2); z: height of its foot."""
    p = np.asarray(p, float); z = np.broadcast_to(np.asarray(z, float), (len(p),)); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); m = max(1, int(round(L[-1]/2.55))); s = np.linspace(0, L[-1], m + 1); at = lambda s, h: np.column_stack([np.interp(s, L, p[:, 0]), np.interp(s, L, p[:, 1]), np.interp(s, L, z) + h]); up = np.array([0, 0, 1.])
    A, B = at(s[:-1] + .07, .06), at(s[1:] - .07, .06); u = unit((B - A)*[1, 1, 0]); n = np.cross(u, up); H = 1.08
    for g in (-1, 1): Q = np.stack([A + g*.009*n, B + g*.009*n, B + g*.009*n + H*up, A + g*.009*n + H*up], 1); lay('HeroRail', Q.reshape(-1, 3), np.repeat(g*n, 4, 0), quads(m), np.zeros((4*m, 2)), np.repeat(RAIL*(1 + .06*cw.rng.normal(size=(m, 1))), 4, 0))
    Q = np.stack([A + H*up - .009*n, B + H*up - .009*n, B + H*up + .009*n, A + H*up + .009*n], 1); lay('HeroRail', Q.reshape(-1, 3), np.tile(up, (4*m, 1)), quads(m), np.zeros((4*m, 2)), RAIL*1.6)
    k = s[1:-1] if closed else s; k = s[:-1] if closed else s; t = np.array([np.interp(k + .05, L, p[:, i]) - np.interp(k - .05, L, p[:, i]) for i in (0, 1)]).T; t = unit(np.column_stack([t, 0*k])); nn = np.cross(t, up)
    for d in (-.045, .045): c = at(k, 0.) + d*t; boxes(c - .008*t - .045*nn - .06*up, 2*.008*t, .09*nn, 1.17*up, 'HeroFrame', POST)
    a = at(s, 1.02); ring.tubes(a[:-1] + .05*np.cross(u, up), a[1:] + .05*np.cross(u, up), .021, 'HeroFrame', POST*1.15, 8, False)


def boxes(o, a, b, c, mat, tone):
    """Boxes from a corner and three edges, (n, 3) each."""
    a, b, c = [np.broadcast_to(v, o.shape) for v in (a, b, c)]; mid = o + (a + b + c)/2
    for p, u, v in ((o, a, b), (o + c, a, b), (o, a, c), (o + b, a, c), (o, b, c), (o + a, b, c)):
        Q = np.stack([p, p + u, p + u + v, p + v], 1); g = unit(np.cross(u, v)); g = np.where(((Q.mean(1) - mid)*g).sum(1)[:, None] < 0, -g, g); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(o)), np.zeros((4*len(o), 2)), tone)


def rails():
    T = sh.terrace; a, b = -4.9 + .1, 9.3 - .1
    f = lambda s0, s1: T.at(np.linspace(s0, s1, 240), 0., -.15)[:, :2]
    rail(f(float(T.of(b)), float(T.of(b, True))), F + .05); rail(f(float(T.of(a, True)), float(T.of(a))), F + .05)
    x = np.linspace(X0 + .2, X1 - .3, 400); x = np.unique(np.concatenate([x, sh.PARAPET[1:-1, 0]]))
    for back in (0, 1): g = 1 if back else -1; rail(np.column_stack([x, g*-(y_out(x) + THICK/2)]), sh.parapet(x) - .01)
    for back in (0, 1):                         # steel rails on the inner parapet of the flights
        g = 1 if back else -1
        for q in (np.linspace(9.6, 22.9, 60), np.linspace(X0 + .3, -5.2, 90)):
            p = np.column_stack([q, g*-(y_in(q) - THICK/2 - .02), sh.parapet(q) + .9]); ring.pipe(p, .024, [0, 0, 1.], 'HeroFrame', POST*1.2, 8); s = p[::5]; ring.tubes(s - [0, 0, .92], s, .018, 'HeroFrame', POST, 6, False); ring.pipe(p - [0, 0, .42], .012, [0, 0, 1.], 'HeroFrame', POST, 6)


def letters():
    """A over the hill side, B over the sea side: white, 3.1 m high, a blue strip round the middle of their depth."""
    arc = lambda cx, cz, rx, rz, a0, a1, n: [(cx + rx*np.cos(t), cz + rz*np.sin(t)) for t in np.radians(np.linspace(a0, a1, n))]; H = 3.1
    def bow(z0, z1, reach): c, r = (z0 + z1)/2, (z1 - z0)/2; return [(.56, z0)] + arc(reach - r, c, r, r, -90, 90, 15) + [(.56, z1), (.56, z1 - .52)] + arc(reach - r, c, r - .5, r - .52, 90, -90, 11) + [(.56, z0 + .52)]
    B = [[(0, 0), (.55, 0), (.55, H), (0, H), (0, H - .52), (0, .52)], bow(0., 1.60, 2.15), bow(1.61, H, 2.0)]
    A = [[(0, 0), (.62, 0), (1.18, H - .62), (1.52, H - .62), (2.08, 0), (2.7, 0), (1.78, H), (.92, H)], [(.86, .78), (1.84, .78), (1.70, 1.28), (1.0, 1.28)]]
    for back, parts, wide in ((0, B, 2.1), (1, A, 2.7)):
        g = 1 if back else -1; x0 = 1.4; y0 = g*69.3; u = -g          # read from outside
        for q in parts:
            for d0, d1, tone, inset in ((-.40, -.07, WHITE*1.12, 0.), (-.07, .07, BLUE, .03), (.07, .40, WHITE*1.12, 0.)):
                P = np.array(q, float); c = P.mean(0); P = c + (P - c)*(1 - inset); ring.loft(np.stack([np.column_stack([x0 + u*(P[:, 0] - wide/2), 0*P[:, 0] + y0 + d, F + .02 + P[:, 1]]) for d in (d0, d1)]), 'HeroPlate', tone)


def build(): terrace(); ground_floor(); [stairs(k) for k in (0, 1)]; rails(); letters()


def hull():
    slab = mason.hull_prism; mir = lambda p, back: [(x, -y) for x, y in p] if back else p; poly = lambda a, b, n: [(a*np.cos(t), b*np.sin(t)) for t in 2*np.pi*np.arange(n)/n]
    slab(poly(sh.WALL[0] + .05, sh.WALL[1] + .05, 32), DEEP, 4.3); slab(poly(*sh.TERRACE, 60), 4.0, F + .05); slab(poly(sh.GLASS[0], sh.GLASS[1] + 1., 36), F, 9.)
    for z0, z1 in ((9., 13.), (13., 18.), (18., 22.5), (22.5, 26.), (26., 30.), (30., 33.6)):
        a = max(x for x in np.arange(5, 95, .5) if sh.crest(x) >= z0 + 1.); b = sh.ROOF[1] if z0 < 20 else 46. if z0 < 24 else 34. if z0 < 28 else 20.; slab(poly(a, b, 32), z0, z1)
    T = sh.terrace; s = np.linspace(0, T.long, 33)
    for u, v in zip(s[:-1], s[1:]):
        p = T.at(np.array([u, v]), 0., 0.)[:, :2]; q = T.at(np.array([v, u]), 0., -.55)[:, :2]; x = p[:, 0].mean()
        if not -6 < x < 10: slab([tuple(k) for k in p] + [tuple(k) for k in q], F, F + 1.2)
    m = 33; S = (np.arange(m) + .5)*T.long/m; p = T.at(S, 0., -2.0)
    for x, y, _ in p[~gap(p[:, 0], 1.)]: wide = 1.2; slab([(x + .55*np.cos(t), y + .55*np.sin(t)) for t in np.radians(np.arange(6)*60)], DEEP, 4.2)
    X = [-74., -62., -50., -38., -28., -19., -9.1, -4.9, -3.2, 2.3, 7.8, 9.3, 12.1, 14.7, 22.4]
    for back in (0, 1):
        for a, b in zip(X[:-1], X[1:]):
            ha, hb = [float(np.interp(v, [-74, -9.1, -4.9, 9.3, 12.1, 14.7, 22.4], [.25, 2.95, F, F, 3.13, 3.13, .25])) for v in (a, b)]; c = mir([(a, y_out(a)), (b, y_out(b)), (b, y_in(b)), (a, y_in(a))], back); slab(c, sh.WAY_IN_TOP if -3.3 < a < 7.7 else DEEP, [ha, hb, hb, ha])
            d = mir([(a, y_out(a)), (b, y_out(b)), (b, y_out(b) + .55), (a, y_out(a) + .55)], back); slab(d, min(ha, hb) - .5 if a > -70 else DEEP, [ha + 1.1, hb + 1.1, hb + 1.1, ha + 1.1])
