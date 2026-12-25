"""What belongs to the tower on the ground: the tall stone portal with its revolving door, the small door on the east side, the paved island, the big sign of the manat, flagpoles, the
fence to the avenue, the two gatehouses with their wide roofs, the hall in the grass behind. Axes as in shape.py. Measured in four photographs from above (README.md)."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt, twist
from curtain import unit, strip, slab, plate
from twist import plates

STONE, DARKER, METAL, WHITE, PAVE, LAWN = (.47, .475, .48), (.30, .305, .31), (.115, .12, .13), (.62, .615, .59), (.46, .455, .44), (.055, .078, .030)
UP = np.array([0, 0, 1.])
ISLAND = [(-30., 28.), (-34., 16.), (-46.5, 4.5), (-47., 0.), (-20.5, -36.6), (-17., -39.), (-13.5, -39.8), (6.5, -39.2), (9.5, -38.), (12., -35.8), (40.6, -3.4), (42., .4), (41.4, 6.), (34.5, 19.), (30., 24.5), (24., 28.)]          # against the clock
TOP, DOOR, SILL, HEAD = 17.1, 3.15, 3.95, 10.6           # top of the portal, of the doors, of the block with the doors, of the tall window
STAND, LEAN, TWIST = (-14.1, -29.3), (-11.3, -24.6), (-45.2, -30.)          # middle of its face on the ground and at the top; which way the face runs, in degrees


# --- the portal ----------------------------------------------------------------------------------------------------------------------------------------------
def ways(z):
    """Along its face, outwards, and the middle of the face at this height. It leans back with the glass and turns with it, but goes straight up and not sideways like the panes."""
    t = np.clip(np.asarray(z, float)/TOP, 0, 1); a = np.radians(TWIST[0] + (TWIST[1] - TWIST[0])*t); e = np.stack([np.cos(a), np.sin(a), 0*a], -1); return e, np.cross(e, UP), np.concatenate([np.array(STAND) + (np.array(LEAN) - np.array(STAND))*t[..., None], 0*t[..., None]], -1)


def half(z, inner=True): t = np.clip(z/TOP, 0, 1); return 2.80 - .16*t if inner else 4.02 - .32*t


def at(u, z, d=0.):
    """A point u metres to the right of its middle line, d metres behind its face. Below the paving straight down."""
    e, n, p = ways(z); q = p + e*u - n*d; q[2] = z; return q


def hole(P):
    """For the glass wall: above zero outside the portal."""
    e, _, p = ways(P[..., 2]); return np.maximum(np.abs(((P - p)*e).sum(-1)) - 3.1, P[..., 2] - 16.2)


def back(z):
    """How far behind the face the glass, and above it the stepped ceiling, lies."""
    n = ways(SILL)[1]; w = at(0, SILL, 5.1); return float((at(0, z) - w)@n) if z <= HEAD else np.interp(z, [HEAD, TOP - .8], [float((at(0, HEAD) - w)@n), .35])


def deepest(s, z, d=None, more=0.):
    """The hind edge of the inner side wall: as far as HEAD it stands upright at the tall window, above it runs along the stepped ceiling back to the face."""
    t = np.clip((z - HEAD)/(TOP - .8 - HEAD), 0, 1); w = 2.30 + (half(TOP - .8) - 2.30)*t + more; p, q = at(s*w, z, (back(z) + .1) if d is None else d), at(s*2.30, HEAD, back(HEAD) + .1); c = at(s*2.30, SILL, 5.2)
    return np.array([*(c + (at(s*w, HEAD) - at(s*2.30, HEAD)))[:2], z]) if z <= HEAD and d is None else p + (c - q)*[1, 1, 0]*(1 - t)


def portal():
    H = np.concatenate([[-3., .12], np.linspace(.12, SILL, 5)[1:], np.linspace(SILL, TOP, 17)[1:]]); t = STONE
    for s in (-1., 1.):
        for a, b in zip(H[:-1], H[1:]):
            i0, i1, o0, o1 = half(max(a, 0)), half(b), half(max(a, 0), False), half(b, False); m = None if a < 0 else 'Dark'
            plates([at(s*i0, a), at(s*o0, a), at(s*o1, b), at(s*i1, b)], 1, 1, tone=t, out=ways(max(a, 0))[1], dark=m, even=.018); deep = lambda z: 6.7 + .6*max(z, 0)/TOP
            plates([at(s*o0, a), at(s*o0, a, deep(a)), at(s*o1, b, deep(b)), at(s*o1, b)], 4, 1, tone=t, out=ways(max(a, 0))[0]*s, dark=m, even=.018)
            if b < SILL + .1: plates([at(s*i0, a), at(s*i0, a, 1.9), at(s*i1, b, 1.9), at(s*i1, b)], 1, 1, tone=t, out=-ways(max(a, 0))[0]*s, dark=m, even=.018)
            elif a < TOP - .9:
                b = min(b, TOP - .8); plates([at(s*half(a), a), deepest(s, a), deepest(s, b), at(s*half(b), b)], 4, 1, tone=t, out=-ways(a)[0]*s, dark='Dark', even=.018)
    lo = TOP - .8; plates([at(-half(lo), lo), at(half(lo), lo), at(half(TOP), TOP), at(-half(TOP), TOP)], 5, 1, tone=t, out=ways(lo)[1], even=.018); plates([at(-half(TOP, False), TOP), at(half(TOP, False), TOP), at(half(TOP, False), TOP, 7.3), at(-half(TOP, False), TOP, 7.3)], 6, 4, tone=t, out=UP, even=.018)
    h = half(lo); w = lo - .035; B = lambda u, z, d: at(u, z, d); d = -.004          # behind the beam over the opening: its lower side and its back, let into the side pieces
    plate([B(-h, w, d), B(h, w, d), B(h, w, .5), B(-h, w, .5)], -UP, 'Panel', (.22, .222, .23)); plate([B(-h, w, d), B(h, w, d), B(h, lo + .01, d), B(-h, lo + .01, d)], ways(lo)[1], 'Panel', STONE)
    for s in (-1, 1): plate([B(s*h, w, d), B(s*h, w, .5), B(s*(h + .4), w, .5), B(s*(h + .4), w, .03)], -UP, 'Panel', (.22, .222, .23)); plate([B(s*(h + .4), w, .03), B(s*(h + .4), w, .5), B(s*(h + .4), w + .4, .5), B(s*(h + .4), w + .4, .03)], ways(lo)[0]*s, 'Dark', DARKER)
    # the ceiling comes down in steps
    S = np.linspace(TOP - .8, HEAD, 9);
    for a, b in zip(S[:-1], S[1:]):
        d0, d1 = back(a), back(b); n = ways(b)[1]; L, R = (lambda z, d: deepest(-1, z, d, .1)), (lambda z, d: deepest(1, z, d, .1)); plates([L(b, d0), R(b, d0), R(a, d0), L(a, d0)], 5, 1, tone=(.075, .08, .09), out=n, even=.02); plates([L(b, d0), R(b, d0), R(b, d1 + .02), L(b, d1 + .02)], 5, 1, tone=(.10, .105, .115), out=-UP, even=.02)
    glasswall(); doors()


def glasswall():
    """Four panes wide, four high, dark lines, upright, deep inside."""
    p0, p1 = at(-2.42, SILL, 5.1), at(2.42, SILL, 5.1); q = lambda p, z: np.array([p[0], p[1], z]); w = cw.flat_wall([q(p0, SILL - .1), q(p1, SILL - .1), q(p1, HEAD + .1), q(p0, HEAD + .1)], ways(SILL)[1]); H = np.linspace(SILL, HEAD + .05, 5)
    for a, b in zip(H[:-1], H[1:]): cw.panes(w, 1.21, a, b, kind='bare', tilt=.002); cw.uprights(w, 1.21, a, b, .06, .05, tone=(.05, .055, .06)); cw.ledges(w, 1.21, a, .07, .06, tone=(.05, .055, .06))


def doors():
    """The low block between the side pieces: a beam of stone, behind it a revolving door and a door on each side."""
    h = half(2.); d = .35; e, n, _ = ways(0.); t = STONE; o = n
    plates([at(-h, DOOR, d), at(h, DOOR, d), at(half(SILL), SILL, d), at(-half(SILL), SILL, d)], 6, 1, tone=t, out=o, even=.018); plates([at(-half(SILL), SILL, d), at(half(SILL), SILL, d), at(2.35, SILL, 5.2), at(-2.35, SILL, 5.2)], 6, 5, tone=t, out=UP, even=.018); plates([at(-h, DOOR, d), at(h, DOOR, d), at(h, DOOR, 2.1), at(-h, DOOR, 2.1)], 4, 1, tone=DARKER, out=-UP)
    D = 1.85; base = at(0, 0., D); g = lambda u, z, y=0.: np.array([*(base + e*u + n*y)[:2], z]); q = lambda u0, u1, z0, z1, y=0.: [g(u0, z0, y), g(u1, z0, y), g(u1, z1, y), g(u0, z1, y)]; F = (.17, .175, .18); black = (.03, .04, .045)
    plate(q(-h - .1, h + .1, -.2, DOOR + .05, -.10), n, 'Dark', (.02, .022, .025)); f = lambda u0, u1, z0, z1, y0=-.05, y1=.06: strip([g(u0, (z0 + z1)/2), g(u1, (z0 + z1)/2)], [UP]*2, [n]*2, ((-(z1 - z0)/2, (z1 - z0)/2), (y0, y1)), tone=F)
    for a, b in ((-2.72, -1.45), (1.45, 2.72)):
        cw.lay('Glass', np.array(q(a + .1, b - .1, .22, 2.35)), np.tile(n, (4, 1)), mason.quads(1), pane(20), (.55,)*3); cw.lay('Glass', np.array(q(a + .1, b - .1, 2.48, DOOR - .08)), np.tile(n, (4, 1)), mason.quads(1), pane(21), (.6,)*3)
        for u in (a, b - .1): f(u, u + .1, .12, DOOR)
        f(a + .1, b - .1, .12, .22); f(a + .1, b - .1, 2.35, 2.48); f(a + .1, b - .1, DOOR - .08, DOOR); s = 1 if a < 0 else -1; x = b - .22 if s > 0 else a + .22; strip([g(x, .9, .12), g(x, 1.7, .12)], [e]*2, [n]*2, ((-.018, .018), (-.018, .018)), tone=(.5, .5, .5))
    A = np.linspace(np.pi, 0, 9); R = 1.22; ring = [np.array([*(base + e*R*np.cos(a) + n*(R*.95*np.sin(a) - .05))[:2], 0.]) for a in A]
    for i, (p, r) in enumerate(zip(ring[:-1], ring[1:])):
        m = unit(np.cross(r - p, UP)); c = (p + r)/2 - base*[1, 1, 0]; m = m if m@c > 0 else -m
        if i not in (3, 4): cw.lay('Glass', np.stack([p + UP*.2, r + UP*.2, r + UP*2.6, p + UP*2.6]), np.tile(m, (4, 1)), mason.quads(1), pane(22), (.6,)*3)
        for z0, z1 in ((.12, .24), (2.56, DOOR)) if i not in (3, 4) else ((2.56, DOOR),): strip([p + UP*(z0 + z1)/2, r + UP*(z0 + z1)/2], [UP]*2, [m]*2, ((-(z1 - z0)/2, (z1 - z0)/2), (-.03, .02)), tone=F)
    for i, p in enumerate(ring): strip([p + UP*.05, p + UP*DOOR], [e]*2, [n]*2, ((-.035, .035), (-.035, .035)), tone=F)
    for a in (.35, 1.92, 2.6): v = e*np.cos(a) + n*np.sin(a); c = np.array([*base[:2], 0.]); strip([c + v*.05 + UP*1.35, c + v*1.1 + UP*1.35], [UP]*2, [np.cross(UP, v)]*2, ((-1.2, 1.2), (-.025, .025)), tone=(.10, .11, .115))


def pane(c): return (np.array([(.03, .03), (.97, .03), (.97, .97), (.03, .97)]) + [c % 8, c//8])/np.array(cw.CELLS)


def east_door():
    """A white box with a flat roof before the east wall, near its left end."""
    a, b = np.array(shape.FOOT['R3']), np.array(shape.FOOT['R2']); u = unit(b - a); n = np.array([u[1], -u[0]]); c = a + u*4.6 - n*1.3; r = lambda x0, x1, y0, y1: [c + u*x0 + n*y0, c + u*x0 + n*y1, c + u*x1 + n*y1, c + u*x1 + n*y0]
    ccw = lambda q: q if mason.area([tuple(p) for p in q]) > 0 else q[::-1]
    slab(ccw(r(-1.75, 1.75, 0, 3.4)), 3.05, 3.4, 'Panel', WHITE)
    for s in (-1, 1): slab(ccw(r(s*1.62 - .12, s*1.62 + .12, 0, 2.7)), -3., 3.06, 'Panel', WHITE)
    p = lambda x, y, z: np.array([*(c + u*x + n*y), z]); o = np.array([*n, 0]); w = cw.flat_wall([p(-1.55, 2.2, .1), p(1.55, 2.2, .1), p(1.55, 2.2, 3.08), p(-1.55, 2.2, 3.08)], o); cw.shop(w, .1, 3.07, (1.04, 2.97), .7)


# --- the ground ----------------------------------------------------------------------------------------------------------------------------------------------
def island():
    p = np.array(ISLAND); q = cw.inset(p, .18); n = len(p); cw.top(q, .12, 'Pave', PAVE); C = [np.column_stack([x, np.full(n, z)]) for x, z in ((p, -3.), (p, .10), (q, .12))]
    for i in range(n): j = (i + 1) % n; g = np.array([*np.cross([*(p[j] - p[i]), 0], UP)[:2], 0]); plate([C[0][i], C[0][j], C[1][j], C[1][i]], g, 'Stone', (.40, .39, .37)); plate([C[1][i], C[1][j], C[2][j], C[2][i]], g*.1 + UP*np.linalg.norm(g), 'Stone', (.46, .45, .43))
    for x, y, a in ((-31., -18.5, .79), (-28.6, -21., .79), (-24., -25.6, .79), (24., -13., .72), (2.5, -35.5, .1)):          # long gratings and low light boxes in the paving
        u = np.array([np.cos(a), -np.sin(a)]) if x < 0 else np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([x, y]); slab([c - u*.9 - v*.25, c + u*.9 - v*.25, c + u*.9 + v*.25, c - u*.9 + v*.25], .05, .145, 'Dark', (.10, .10, .105))


def manat():
    """The sign of the money as a sculpture: half a ring of white metal, black inside, cut through by a slanting bar."""
    e, n, _ = ways(0.); c = at(8.0, .12, 2.2); f = unit(n + .25*e); r = np.cross(UP, f); A = np.linspace(0, np.pi, 25); P = [c + (r*np.cos(a)*1.72 + UP*np.sin(a)*1.95) for a in A]; w = lambda a: .50 + .30*np.sin(a)
    T = np.gradient(np.array(P), axis=0); O = unit(np.cross(T, f)); O = np.where(((np.array(P) - c)*O).sum(1)[:, None] < 0, -O, O); In = np.array([p - o*w(a)*.36 for p, o, a in zip(P, O, A)]); F = np.array([f*(.30 + .5*np.sin(a)) for a in A]); B = -F*1.1; P = np.array(P)
    for i in range(24):
        j = i + 1; k = [i, j]; cq = lambda x, y, m, mat, t: plate([x[i], x[j], y[j], y[i]], m, mat, t); cq(P + F, In + F, f, 'Panel', (.72, .72, .70)); cq(P + F, P + B, O[k].mean(0), 'Dark', (.045, .045, .05)); cq(In + F, In + B*.2, -O[k].mean(0), 'Dark', (.03, .03, .035)); cq(P + B, In + B*.2, -f, 'Dark', (.045, .045, .05))
    a, b = c + f*1.15 + r*.10 - UP*.1, c + f*.62 - r*.02 + UP*2.35; t = unit(b - a); m = unit(np.cross(r, t)); m = m if m@f > 0 else -m; strip([a, b], [r]*2, [m]*2, ((-.13, .13), (-.05, .02)), 'Panel', (.72, .72, .70)); strip([a - m*.06, b - m*.06], [r]*2, [m]*2, ((-.125, .125), (-1.0, .0)), 'Dark', (.045, .045, .05))


def pole(x, y, z0, z1, r0, r1, tone, mat='Frame', n=8):
    A = np.arange(n + 1)*2*np.pi/n; d = np.stack([np.cos(A), np.sin(A), 0*A], 1); a, b = np.array([x, y, z0]), np.array([x, y, z1])
    for i in range(n): plate([a + d[i]*r0, a + d[i + 1]*r0, b + d[i + 1]*r1, b + d[i]*r1], d[i] + d[i + 1], mat, tone)
    plate([b + q*r1 for q in d[:-1]], UP, mat, tone)


def flags():
    """Three poles east of the front corner, with the flag of the country: blue, red, green; the small white moon is left to the picture one has in mind at that distance."""
    for k, (x, y) in enumerate(((-3.3, -37.3), (-.3, -37.), (2.4, -36.8))):
        pole(x, y, -.5, 12.3, .075, .04, (.62, .62, .62)); pole(x, y, .10, .20, .22, .20, (.5, .5, .5)); S = np.linspace(0, 1, 13); d = unit(np.array([.94, .34, 0.])); o = np.array([-d[1], d[0], 0]); r = np.random.default_rng(5 + k).uniform(0, 6)
        P = lambda s, v: np.array([x, y, 10.3]) + d*(.07 + s*2.5) + o*(.24*s*np.sin(5.5*s + r)) + UP*(1.75*v - .75*s**1.5 + .12*np.sin(4*s + r)*s)
        for a, b in zip(S[:-1], S[1:]):
            for j, t in enumerate(((.03, .22, .06), (.55, .02, .03), (.0, .27, .52))):
                q = np.array([P(a, j/3), P(b, j/3), P(b, (j + 1)/3), P(a, (j + 1)/3)]); g = unit(np.cross(q[2] - q[0], q[3] - q[1])); g = g if g@o > 0 else -g; plate(q + g*.006, g, 'Paint', t); plate(q - g*.006, -g, 'Paint', t)
                if j == 1 and .3 < (a + b)/2 < .62: m = q.mean(0); h = [m + (p - m)*[.9, .9, .36] for p in q]; [plate(np.array(h) + g*s*.012, g*s, 'Paint', (.75, .75, .75)) for s in (1, -1)]


def fence():
    """Thin upright bars on a low pale wall along the avenue, each a little out of true."""
    r = cw.rng; L = np.array([(-67., -46.9), (-30., -46.4), (17., -45.9), (59., -45.4)])
    for a, b in zip(L[:-1], L[1:]):
        d = unit(b - a); n = np.array([d[1], -d[0]]); l = np.linalg.norm(b - a); slab([a + n*.16, b + n*.16, b - n*.16, a - n*.16], -3., .38, 'Stone', (.44, .43, .41)); D = np.array([*d, 0]); N = np.array([*n, 0]); x = np.arange(.09, l, .17) + r.normal(0, .012, int(np.ceil((l - .09)/.17))); k = len(x)
        P = np.array([*a, 0.]) + D*x[:, None]; lean = r.normal(0, .035, k)[:, None]*D + r.normal(0, .02, k)[:, None]*N; R = lambda z, l_: np.stack([P + l_ + s*D*.022 + q*N*.03 + UP*z for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1); cw._bar('Frame', R(.36, lean*0), R(2.65, lean), (.20, .205, .21)); T = R(2.65, lean); cw.lay('Frame', T.reshape(-1, 3), np.tile(UP, (k*4, 1)), mason.quads(k), np.zeros((k*4, 2)), (.20, .205, .21))
        for z in (.62, 2.2): strip([np.array([*(a + d*.02), z]), np.array([*(b - d*.02), z])], [UP]*2, [N]*2, ((-.025, .025), (-.075, -.032)), tone=(.16, .165, .17))


# --- gatehouses and hall -------------------------------------------------------------------------------------------------------------------------------------
def box(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def lid(rim, under, foot, top, white, tone=METAL, sink=.0):
    """A wide flat roof like a dish turned over: thin at its edge, thick where it stands on the walls. rim, foot, white: x0, x1, y0, y1 of the edge, of the body below and of the pale middle."""
    P = lambda q, z: [np.array([*p, z]) for p in box(*q)]; a, b, c, d = P(np.array(foot) + [.06, -.06, .06, -.06], under), P(rim, top - .22), P(rim, top), P(white, top + .10); x = [d_ - [0, 0, sink] for d_ in P(white, top + .10)]; out = [(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)]
    for i in range(4):
        j = (i + 1) % 4; o = np.array(out[i], float); m = max(2, round(np.linalg.norm(b[j] - b[i])/2.2)); plates([a[i], a[j], b[j], b[i]], m, 3, 'Panel', tone, -UP, .008, .012); plate([b[i] - UP*.03, b[j] - UP*.03, c[j], c[i]], o, 'Panel', np.array(tone)*1.3); plate([b[i] - UP*.03, b[j] - UP*.03, b[j] - UP*.03 - o*.1, b[i] - UP*.03 - o*.1], -UP, 'Panel', np.array(tone)*1.3); plates([c[i], c[j], d[j], d[i]], m, 1, 'Panel', np.array(tone)*1.25, UP, 0., .02, dark=None)
        if sink: plate([x[i], x[j], d[j], d[i]], -o, 'Panel', np.array(tone)*1.2)
    plate(a, -UP, 'Panel', np.array(tone)*.8); plate(x, UP, 'Roof', WHITE if not sink else (.30, .30, .30))


def gates():
    lid((-87.5, -61.3, -18.3, 2.), 5., (-83., -65.8, -14., -2.4), 6.5, (-84.6, -64.2, -15.2, -1.3)); cw.block(box(-83., -74.5, -14., -2.4), -3., 5., .0, {}, 'Stone', (.40, .395, .38), roof='Dark', sink=.2, rim=.3); cw.block(box(-71.5, -65.9, -13., -3.4), -3., 5., .0, glassy=(0, 1, 2, 3), roof='Dark', sink=.2, rim=.2, mat='Stone', dark=.8)
    lid((59.5, 101.5, -17.5, 17.5), 5.6, (65.5, 96., -12., 12.), 7.5, (63.5, 97.5, -13.8, 13.8)); cw.block(box(78., 96., -12., 12.), -3., 5.6, .0, {}, 'Stone', (.40, .395, .38), roof='Dark', sink=.2, rim=.3); cw.block(box(69.5, 78.1, -8., 8.), -3., 5.6, .0, glassy=(0, 2, 3), roof='Dark', sink=.2, rim=.2, mat='Stone', dark=.8)
    for x in (66.5, 73., 80., 87., 94.):
        for y in (-13.4, 13.4): slab(cw.inset(box(x - .22, x + .22, y - .22, y + .22), 0), -3., 6.1, 'Stone', (.42, .415, .40))
    Q = [(103., -21.), (108., -21.), (108., 19.), (76., 19.), (76., 18.3), (103., 18.3)]; slab(Q[:3] + [(103., 19.)], -3., 5., 'Stone', (.36, .365, .37)); slab([(76., 18.3), (102.98, 18.3), (102.98, 19.), (76., 19.)], -3., 4.99, 'Stone', (.36, .365, .37))


def grass(q, z, n):
    """A sloping lawn: a bent field in small pieces, so that it is not a mirror-flat sheet."""
    twist.plates(q, *n, mat='Grass', tone=LAWN, joint=0., even=.06, dark=None, out=UP, size=3.)


def mound(top, foot, z, roof=True):
    a, b = [np.array([*p, -.6]) for p in box(*foot)], [np.array([*p, z]) for p in box(*top)]
    for i in range(4): j = (i + 1) % 4; grass([a[i], a[j], b[j], b[i]], 0, (6, 3))
    if roof: q = box(*top); slab(q, z - .1, z + .22, 'Stone', (.40, .395, .39))


def hall():
    """The building in the grass behind: lawns climb to a wide dark roof, open in the middle, where the machines stand in rows."""
    foot, top = (-39., 25., 88., 152.), (-24., 10., 103., 137.); a, b = [np.array([*p, -.6]) for p in box(*foot)], [np.array([*p, 7.6]) for p in box(*top)]
    for i in range(4): j = (i + 1) % 4; grass([a[i], a[j], b[j], b[i]], 0, (14, 5))
    cw.block(box(-24.2, 10.2, 102.8, 137.2), -3., 8.3, .0, {}, 'Stone', (.30, .305, .31), roof='Dark', sink=.3, rim=.4); lid((-30., 16., 97., 143.), 8.0, (-24.2, 10.2, 102.8, 137.2), 10., (-22.5, 8.5, 104.5, 135.5), sink=1.5)
    for y in np.arange(108., 133., 4.4):
        for x in np.arange(-20., 7., 2.7): slab(box(x - 1.05, x + 1.05, y - .95, y + .95), 8.5, 10.05 + .1*((x*3 + y) % 2), 'Roof', (.55, .55, .55)); slab(box(x - .6, x + .6, y - .6, y + .6), 10., 10.32, 'Dark', (.08, .08, .085))
        pipe([(-21., y + 1.9, 9.2), (7.4, y + 1.9, 9.2)])
    pipe([(7.4, 106., 9.35), (7.4, 134., 9.35)], .32); pipe([(-21., 134., 9.3), (7.4, 134., 9.3)], .28)
    for s in (-1, 1): x = -6. + s*2.1; P = [np.array([x, y, z]) for y, z in ((87., -.3), (87., .7), (103., 8.2), (103., -.3))]; plate(P, (s, 0, 0), 'Stone', (.42, .415, .40)); plate([p - [s*.35, 0, 0] for p in P], (-s, 0, 0), 'Stone', (.42, .415, .40)); plate([P[1], P[2], P[2] - [s*.35, 0, 0], P[1] - [s*.35, 0, 0]], (0, -.4, 1), 'Stone', (.46, .455, .44)); plate([P[0], P[1], P[1] - [s*.35, 0, 0], P[0] - [s*.35, 0, 0]], (0, -1, 0), 'Stone', (.42, .415, .40))
    n = 34
    for i in range(n): y, z = 88. + 15.*i/n, .12 + 7.5*(i + 1)/n; slab(box(-7.76, -4.24, y, y + 15./n + .02), z - .5, z, 'Stone', (.44, .435, .42))
    mound((-27., -13.5, 65.5, 83.), (-31.5, -9., 61., 87.5), 2.6); mound((9., 20.8, 73., 90.), (5.5, 24.5, 69.5, 93.5), 2.6)


def pipe(line, r=.16): line = np.array(line, float); strip(line, [np.cross(UP, unit(line[1] - line[0]))]*2, [UP]*2, ((-r, r), (-r, r)), mat='Paint', tone=(.02, .16, .50))


RAMP_IN, RAMP_OUT = [(91., 50.5), (88., 60.), (79., 70.), (66., 77.), (47., 80.)], [(103., 53.), (99.5, 67.), (89., 80.), (71., 90.), (47., 95.)]


def along(p, s): p = np.array(p); t = np.linspace(0, 1, len(p)); return np.stack([np.polyval(np.polyfit(t, p[:, k], 3), s) for k in (0, 1)], 1)


def ramp():
    """The way down to the garage: walls along the curve, the mouth. The road in it falls 4.6 m; the map must open the ground there (README.md), else only the walls look out."""
    s = np.linspace(0, 1, 21)
    I, O = along(RAMP_IN, s), along(RAMP_OUT, s); z = np.interp(s, [0, .12, 1], [.05, -.3, -4.7])
    for i in range(20):
        j = i + 1; plate([(*I[i], z[i]), (*O[i], z[i]), (*O[j], z[j]), (*I[j], z[j])], UP, 'Stone', (.17, .17, .165))
        for A, g in ((I, 1), (O, -1)): d = unit(A[j] - A[i]); m = np.array([d[1], -d[0]])*g; m = m if m@((I + O)[i]/2 - A[i]) > 0 else -m; a, b = A[i], A[j]; q = [a - m*.35, b - m*.35, b, a]; q = q if mason.area([tuple(p) for p in q]) > 0 else q[::-1]; slab(q, -5.6, .85, 'Stone', (.42, .415, .40))
    a, b = I[-1], O[-1]; u = unit(b - a); w = np.array([-1., 0.]); L = np.linalg.norm(b - a); r = lambda x0, x1, y0, y1: [a + u*x0 + w*y0, a + u*x1 + w*y0, a + u*x1 + w*y1, a + u*x0 + w*y1]; o = lambda q: q if mason.area([tuple(p) for p in q]) > 0 else q[::-1]
    slab(o(r(-.35, L + .35, 0, 1.6)), -.9, .95, 'Stone', (.40, .395, .385)); slab(o(r(L/2 - .25, L/2 + .25, .3, 5.)), -5.6, -.85, 'Stone', (.36, .355, .35)); plate([(*p, z_) for p, z_ in ((a + w*5, -5.6), (b + w*5, -5.6), (b + w*5, -.8), (a + w*5, -.8))], (1, 0, 0), 'Dark', (.02, .02, .02)); plate([(*a, -.88), (*b, -.88), (*(b + w*5), -.88), (*(a + w*5), -.88)], (0, 0, -1), 'Dark', (.06, .06, .06)); plate([(*a, -4.7), (*b, -4.7), (*(b + w*5), -4.7), (*(a + w*5), -4.7)], UP, 'Dark', (.06, .06, .06))
    for x0, x1, y0, y1, z0, z1 in ((-.35, 0., .02, 5.3, -5.6, -.86), (L, L + .35, .02, 5.3, -5.6, -.86), (-.35, L + .35, 5.02, 5.35, -5.6, -.86), (-.35, L + .35, 1.58, 5.35, -.87, -.1)): slab(o(r(x0, x1, y0, y1)), z0, z1, 'Stone', (.2, .2, .2))          # the piece under the lawn


def build(): portal(); east_door(); island(); manat(); flags(); fence(); gates(); hall(); ramp()


def hull():
    m = lambda q: shape.to_model(np.column_stack([np.array(q, float), np.zeros(len(q))]))[:, :2]; H = mason.hull_prism
    e, n, _ = ways(0.)
    for s in (-1, 1): p = at(0, 0.)[:2]; q = [p + (e*s*2.8)[:2], p + (e*s*4.04)[:2], p + (e*s*4.04 - n*6)[:2], p + (e*s*2.8 - n*6)[:2]]; H(m(q), -3., 9.)
    p = at(0, 0., 1.9)[:2]; H(m([p - (e*2.8)[:2], p + (e*2.8)[:2], p + (e*2.8 - n*4.)[:2], p - (e*2.8 + n*4.)[:2]]), -3., 3.95); p = np.array(ISLAND)
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    for f in tessellate_polygon([[Vector((*q, 0.)) for q in p]]): H(m([p[i] for i in f]), -3., .12)
    for q, a, b in ((box(-83., -74.5, -14., -2.4), -3., 5.), (box(-71.5, -65.9, -13., -3.4), -3., 5.), (box(-87.5, -61.3, -18.3, 2.), 5., 6.6), (box(78., 96., -12., 12.), -3., 5.6), (box(69.5, 78.1, -8., 8.), -3., 5.6), (box(59.5, 101.5, -17.5, 17.5), 5.6, 7.6), (box(103., 108., -21., 19.), -3., 5.), (box(76., 102.98, 18.3, 19.), -3., 5.), (box(-24.2, 10.2, 102.8, 137.2), -3., 8.3), (box(-30., 16., 97., 143.), 8.3, 10.1)): H(m(q), a, b)
    for a, b in zip([(-67., -46.9), (-30., -46.4), (17., -45.9)], [(-30., -46.4), (17., -45.9), (59., -45.4)]): a, b = np.array(a), np.array(b); H(m([a + [0, -.3], b + [0, -.3], b + [0, .3], a + [0, .3]]), -3., 2.65)
    for foot, top, z in (((-39., 25., 88., 152.), (-24., 10., 103., 137.), 7.6), ((-31.5, -9., 61., 87.5), (-27., -13.5, 65.5, 83.), 2.82), ((5.5, 24.5, 69.5, 93.5), (9., 20.8, 73., 90.), 2.82)):
        A, B = m(box(*foot)), m(box(*top)); V = np.concatenate([np.column_stack([A, np.full(4, -.6)]), np.column_stack([B, np.full(4, z)])]); F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [f for i in range(4) for j in [(i + 1) % 4] for f in ((i, j, j + 4), (i, j + 4, i + 4))]; mason.hull.append((V, np.array(F)))
    for x, y in ((-3.3, -37.3), (-.3, -37.), (2.4, -36.8)): H(m(box(x - .27, x + .27, y - .27, y + .27)), -.5, 12.)
    s = np.linspace(0, 1, 8); I, O = along(RAMP_IN, s), along(RAMP_OUT, s)
    for A, B in ((I, O), (O, I)):
        for i in range(7): d = unit(A[i + 1] - A[i]); g = np.array([d[1], -d[0]]); g = g if g@(A[i] - B[i]) > 0 else -g; q = [A[i], A[i + 1], A[i + 1] + g*.5, A[i] + g*.5]; H(m(q if mason.area([tuple(p) for p in q]) > 0 else q[::-1]), -5.6, .85)
