"""The shaft of the SOFAZ Tower: four glass walls with cut-in corners, the storey of the machines, four white pillars on the diagonals with beams to the drum in the middle, the mast."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt, twist
from curtain import unit, strip, plate
from twist import plates
from shape import HALF, NOTCH, DECK, GLASS, LINES, UPPER, STRIP, BANDS, PARAPET, TOP, BEAM, THICK, DEEP, IN_R, OUT_R, UP_TOP, MAST, diagonal

WHITE, GREY, BLACK, LINE = (.60, .59, .55), (.15, .155, .165), (.02, .022, .024), (.055, .075, .075)
Z = np.array([0, 0, 1.]); SIDES = [((0, -1), 0), ((1, 0), 1), ((0, 1), 0), ((-1, 0), 1)]          # outward direction; which half of HALF lies along the wall


def side(k):
    """A wall as (outwards, along to the right seen from outside, half length without the notches, distance)."""
    (nx, ny), i = SIDES[k]; n = np.array([nx, ny, 0.]); e = np.cross(Z, n); return n, e, HALF[i] - NOTCH, HALF[1 - i]


def wall(k):
    n, e, h, d = side(k); return lt.Face(lambda a, z: n*d + e*((np.asarray(a, float)/6. - 1)*h)[..., None] + Z*np.asarray(z, float)[..., None], n)


def rooms(k, seed):
    """Which picture a pane gets. Behind the outer glass stands a second wall with windows two panes wide; on the long sides the three in the middle are single."""
    r = np.random.default_rng(seed); luck = r.integers(0, 6, (12, 40)); half = r.integers(0, 4, (12, 40)); left = np.array([1, 0]*6) if k % 2 == 0 else np.array([1, 0, 1, 0, 2, 2, 2, 2, 1, 0, 1, 0])
    return lambda i, j, c: np.where(left[i] == 1, luck[i, j], np.where(left[i] == 0, 6 + luck[i, j], 12 + half[i, j]))


def walls():
    A = np.arange(13.); low = np.array([DECK - .5] + LINES[:-1]), np.array(LINES); up = np.array([BANDS[1][1]] + UPPER[1:-1]), np.array(UPPER[1:])
    for k in range(4):
        f = wall(k); s = np.random.default_rng(90 + k)
        for q, (a, b) in enumerate((low, up)):
            lt.panes(f, A, a, b - STRIP, tilt=.0016, cell=rooms(k, 10*k + q)); lt.panes(f, A, b - STRIP, b, tilt=.0016, cell=lambda i, j, c: 16 + (i*7 + j*3) % 4); lt.uprights(f, A, a, b, .07, .05, .06, tone=LINE)
            lt.ledges(f, A, b, .07, .055, .06, tone=LINE); lt.ledges(f, A, b - STRIP, .06, .052, .06, tone=LINE)
        machines(k)
    for sx in (-1, 1):          # the cut-in corners: two narrow panes at each storey
        for sy in (-1, 1):
            c = np.array([sx, sy])*HALF; i = c - np.array([sx, sy])*NOTCH; Q = [DECK - .5] + LINES + [BANDS[1][1]] + UPPER[1:]
            for a, b in zip(Q[:-1], Q[1:]):
                if a == LINES[-1]: continue
                for p, n in (((i[0], c[1]), (sx, 0, 0)), ((c[0], i[1]), (0, sy, 0))): p, q = [np.array([*x, 0.]) for x in (p, i)]; plate([p + Z*a, q + Z*a, q + Z*b, p + Z*b], n, 'Glass', (.8, .95, .85), uv=cell(17)); b_ = b - .004*abs(n[0]); strip([p + Z*b_ - np.array(n)*.03, q + Z*b_ - np.array(n)*.03], [Z]*2, [n]*2, ((-.035, .035), (0, .06)), tone=LINE)


def cell(c): return (np.array([(.05, .05), (.95, .05), (.95, .95), (.05, .95)]) + [c % 8, c//8])/np.array(cw.CELLS)


def machines(k):
    """The open storey: grey posts, behind them dark louvres; on the long sides glass in the middle."""
    n, e, h, d = side(k); z0, z1 = BANDS[0][1] - .05, BANDS[1][0] + .05; m = h/6; p = lambda a, z, y=0.: n*(d - .22 - y) + e*a + Z*z
    holes = [(-h + m*(2*i + .22), -h + m*(2*i + 1.78)) for i in range(6)] if k % 2 == 0 else [(-h + .85*m, -h + 2.0*m), (-h + 2.4*m, -h + 3.8*m), (h - 3.8*m, h - 2.4*m), (h - 2.0*m, h - .85*m)]
    if k % 2: q = np.linspace(-2*m, 2*m, 5); [plate([p(a, z0, -.08), p(b, z0, -.08), p(b, z1, -.08), p(a, z1, -.08)], n, 'Glass', (.8,)*3, uv=cell(12 + i)) for i, (a, b) in enumerate(zip(q[:-1], q[1:]))]; [strip([p(a, z0, -.08), p(a, z1, -.08)], [e]*2, [n]*2, ((-.035, .035), (-.02, .05)), tone=LINE) for a in q]
    X = [-h - .28] + [x for q in holes for x in q] + [h + .28]
    for a, b in zip(X[::2], X[1::2]): plate([p(a, z0), p(b, z0), p(b, z1), p(a, z1)], n, 'Frame', GREY)
    for a, b in holes:
        o = lambda x, z, y: p(x, z, y); plate([o(a, z0, .7), o(b, z0, .7), o(b, z1, .7), o(a, z1, .7)], n, 'Dark', BLACK); [plate([o(x, z0, 0), o(x, z0, .7), o(x, z1, .7), o(x, z1, 0)], e*s, 'Dark', BLACK) for x, s in ((a, 1), (b, -1))]; plate([o(a, z0, 0), o(b, z0, 0), o(b, z0, .7), o(a, z0, .7)], Z, 'Dark', BLACK); plate([o(a, z1, 0), o(b, z1, 0), o(b, z1, .7), o(a, z1, .7)], -Z, 'Dark', BLACK)
        for z in np.arange(z0 + .3, z1 - .1, .30): t = unit(n + .9*Z); strip([p(a - .01, z, .25), p(b + .01, z, .25)], [np.cross(e, t)]*2, [t]*2, ((-.13, .13), (-.012, .012)), 'Dark', (.045, .043, .042), caps=False)


def square(h): x, y = np.broadcast_to(h, 2); return [(-x, -y), (x, -y), (x, y), (-x, y)]


def ring(z0, z1, out, tone=WHITE):
    """A white ledge of plates all round the shaft."""
    cw.slab(square(HALF + out - .03), z0 + .005, z1 - .005, 'Panel', np.array(tone)*.8)
    for k in range(4):
        n, e, h, d = side(k); h = h + NOTCH + out; p = lambda a, z, y=0.: n*(d + out - y) + e*a + Z*z; plates([p(-h, z0), p(h, z0), p(h, z1), p(-h, z1)], 12, 1, tone=tone, out=n, even=.02); q = h - .5
        plates([p(-h, z1), p(h, z1), p(q, z1, .5), p(-q, z1, .5)], 12, 1, tone=tone, out=Z, even=.02); plates([p(-h, z0), p(h, z0), p(q, z0, .5), p(-q, z0, .5)], 12, 1, tone=tone, out=-Z, even=.02)


def roof():
    cw.block(square(HALF + .02), GLASS, PARAPET - .02, .0, {}, 'Panel', np.array(WHITE)*.9, rim=.45, roof='Roof', rooftone=(.34, .335, .32), sink=.9)
    for k in range(4): n, e, h, d = side(k); h += NOTCH + .05; p = lambda a, z, y=0.: n*(d + .05 - y) + e*a + Z*z; plates([p(-h, GLASS), p(h, GLASS), p(h, PARAPET), p(-h, PARAPET)], 12, 1, tone=WHITE, out=n, even=.02); plates([p(-h, PARAPET), p(h, PARAPET), p(h - .5, PARAPET, .5), p(-h + .5, PARAPET, .5)], 12, 1, tone=WHITE, out=Z, even=.02); plate([p(-h, GLASS), p(h, GLASS), p(h - .3, GLASS, .3), p(-h + .3, GLASS, .3)], -Z, 'Panel', np.array(WHITE)*.8)
    cw.block(square((9.9, 10.6)), 100., 103.2, .0, {}, 'Panel', np.array(WHITE)*.85, rim=.3, roof='Roof', rooftone=(.4, .4, .38), sink=.25)
    a, b = np.array(square((8.5, 8.9))), np.array(square((7.9, 7.9)))          # the machines under the drum, in a coat of dark louvres that leans inwards
    for i in range(4):
        j = (i + 1) % 4; q = np.array([[*a[i], 102.9], [*a[j], 102.9], [*b[j], 106.3], [*b[i], 106.3]]); n = np.cross(q[1] - q[0], q[3] - q[0]); plate(q, n, 'Dark', (.022, .023, .025)); n = unit(n)
        for t in np.linspace(.06, .97, 13): u, w = q[0] + (q[3] - q[0])*t, q[1] + (q[2] - q[1])*t; strip([u, w], [unit(q[3] - q[0])]*2, [n]*2, ((-.05, .05), (-.02, .05)), 'Dark', (.045, .047, .05))
    cw.top(b, 106.3, 'Roof', (.08, .08, .085))


# --- pillars, beams, drum ------------------------------------------------------------------------------------------------------------------------------------
def pillars():
    """Each frame is one piece in the plane of its diagonal: a pillar outside, a beam from its top to the drum, clad with plates half a storey high."""
    rows = np.append(np.arange(DECK - 1., BEAM - .5, 2.01), BEAM); v = (rows - rows[0])/(rows[-1] - rows[0]); w = THICK/2
    for sx in (-1, 1):
        for sy in (-1, 1):
            d, c = diagonal(sx, sy); p = lambda r, s, z: d*r + c*s*w + Z*z
            for s in (-1, 1):
                plates([p(IN_R, s, rows[0]), p(OUT_R, s, rows[0]), p(OUT_R, s, BEAM), p(IN_R, s, BEAM)], 0, 0, tone=WHITE, out=c*s, even=.02, marks=(np.linspace(0, 1, 4), v)); plates([p(IN_R, s, BEAM), p(OUT_R, s, BEAM), p(OUT_R, s, TOP), p(IN_R, s, TOP)], 3, 2, tone=WHITE, out=c*s, even=.02)
                plates([p(5., s, BEAM), p(IN_R, s, BEAM), p(IN_R, s, TOP), p(5., s, TOP)], 7, 2, tone=WHITE, out=c*s, even=.02)
            plates([p(IN_R, -1, rows[0]), p(IN_R, 1, rows[0]), p(IN_R, 1, BEAM), p(IN_R, -1, BEAM)], 0, 0, tone=WHITE, out=-d, even=.02, marks=(np.array([0, 1.]), v))
            v2 = np.append(v*(BEAM - rows[0]), [(BEAM + TOP)/2 - rows[0], TOP - rows[0]])/(TOP - rows[0]); plates([p(OUT_R, -1, rows[0]), p(OUT_R, 1, rows[0]), p(OUT_R, 1, TOP), p(OUT_R, -1, TOP)], 0, 0, tone=WHITE, out=d, even=.02, marks=(np.array([0, 1.]), v2))
            plates([p(5., -1, TOP), p(OUT_R, -1, TOP), p(OUT_R, 1, TOP), p(5., 1, TOP)], 9, 1, tone=np.array(WHITE)*.95, out=Z, even=.02); plates([p(5., -1, BEAM), p(IN_R, -1, BEAM), p(IN_R, 1, BEAM), p(5., 1, BEAM)], 7, 1, tone=WHITE, out=-Z, even=.02)
            r = shape.NEAR - NOTCH*1.38
            for z in (24.85, 32.89, 40.93, 48.97, 56.4, 65.8, 73.65, 81.5, 89.5, 100.0): strip([d*r + Z*(z - .38), d*(IN_R + .06) + Z*(z - .38)], [c]*2, [Z]*2, ((-.36, .36), (-.36, .36)), 'Frame', (.085, .09, .10))


def lathe(line, n, mat, tone, rows=None, out=True):
    """Plates round the upright axis: line = (radius, height) from below."""
    line = np.array(line, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))]); at = lambda a, b: np.stack([np.interp(b, s, line[:, 0])*np.sin(2*np.pi*a/n), -np.interp(b, s, line[:, 0])*np.cos(2*np.pi*a/n), np.interp(b, s, line[:, 1])], -1)
    f = lt.Face(at, lambda P: P*[1, 1, 0]*(1 if out else -1), step=.05); B = s if rows is None else np.linspace(0, s[-1], rows + 1); lt.panels(f, np.arange(n + 1.), B[:-1], B[1:], mat=mat, tone=tone, joint=.014, even=.02); a, b = np.meshgrid(np.arange(n + 1.), B); P = at(a, b); o = P*[1, 1, 0]*(1 if out else -1); lt.sheet(P - unit(o)*.014, o, 'Dark')


def drum():
    circle = lambda r, n: [(r*np.sin(2*np.pi*i/n), -r*np.cos(2*np.pi*i/n)) for i in range(n)]; lathe(shape.DRUM, 48, 'Panel', WHITE); r0 = shape.DRUM[0][0]; cw.top(circle(r0 - .003, 48), BEAM + .002, 'Panel', np.array(WHITE)*.9, up=False); lathe([(4.6, 106.2), (4.6, BEAM + .05)], 24, 'Panel', WHITE, 1)
    cw.top(circle(shape.DRUM[-1][0] - .003, 48), TOP - .002, 'Panel', np.array(WHITE)*.9); lathe([(shape.UP, TOP - .05), (shape.UP, UP_TOP)], 32, 'Panel', WHITE, 4); cw.top(circle(shape.UP - .003, 32), UP_TOP - .002, 'Roof', (.45, .45, .43))
    pole(0, 0, UP_TOP - .1, 122., .17, .15); pole(0, 0, 122., 127.5, .11, .10); pole(0, 0, 127.5, MAST, .07, .05); pole(1.5, -1.6, UP_TOP - .1, 119.4, .05, .04)
    for z in (118.0, 118.5, 119.0): strip([np.array([.9, -1.6, z]), np.array([2.1, -1.6, z])], [Z]*2, [(0, 1., 0)]*2, ((-.03, .03), (-.03, .03)), tone=(.5, .5, .5))
    strip([np.array([.25, 0, 131.2]), np.array([-.05, 0, 131.2])], [Z]*2, [(0, 1., 0)]*2, ((-.12, .12), (-.1, .1)), tone=(.3, .3, .3))


def pole(x, y, z0, z1, r0, r1, tone=(.42, .42, .42), n=8):
    A = np.arange(n + 1)*2*np.pi/n; d = np.stack([np.cos(A), np.sin(A), 0*A], 1); a, b = np.array([x, y, z0]), np.array([x, y, z1])
    for i in range(n): plate([a + d[i]*r0, a + d[i + 1]*r0, b + d[i + 1]*r1, b + d[i]*r1], d[i] + d[i + 1], 'Frame', tone)
    plate([b + q*r1 for q in d[:-1]], Z, 'Frame', tone)


def build():
    walls()
    for a, b in BANDS: ring(a, b, .16)
    roof(); pillars(); drum()


def hull():
    H = mason.hull_prism; H(square(HALF), DECK - .5, PARAPET); H(square((9.9, 10.6)), PARAPET - .5, 106.3); c = lambda r, n: [(r*np.sin(2*np.pi*i/n), -r*np.cos(2*np.pi*i/n)) for i in range(n)]; H(c(6.8, 16), 106., TOP); H(c(4.03, 12), TOP - .1, UP_TOP); H(square(.3), UP_TOP - .1, MAST)
    for sx in (-1, 1):
        for sy in (-1, 1):
            d, e = diagonal(sx, sy); q = lambda r0, r1: [tuple((d*r + e*s*THICK/2)[:2]) for r, s in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]; H(q(IN_R, OUT_R), DECK - 1., TOP); H(q(5., IN_R + .1), BEAM, TOP)
