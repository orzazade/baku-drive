"""Radisson Hotel Baku (Park Inn by Radisson before), Azadlıq avenue 1: a long tower of warm grey stone plates and blue-green glass, nine floors, a low wing over the driveway behind it and a low hall with a canopy beside it.
Metres. x to the right of the front (east-north-east), y to the back, z up. The front y = 0 looks to Neftçilər avenue; the end x = -34 looks to the side street."""
import numpy as np
import bodies as b, stately as t, mason, fonttext
from curtain import lay as put
from faced import Side, lin

XW, XE, YN = -34., 33.9, 18.3                                    # the tower
H, S0, SH = 3.09, 12.15, 2.52                                    # floor to floor, foot of the lowest corner glass, its height
Q0, QH = 13.25, 1.92                                             # windows of the front, lowest on floor -2
BAND, ROOF0, ROOF = 32.45, 35.25, 36.5                           # the plain band ends; the roof plate
DEEP, ZG = -8., -1.                                              # foot in the ground; the pavement
PITCH, PROW, OUT = 6.4, -22.9, .95                               # columns of the front; middle of the prow, how far it stands out
DOOR = (-28.2, -17.3)                                             # the entrance
PX, PY, PT = -9., 35.6, 13.2                                     # the wing over the driveway
AX0, AX, AY, AB, AT = 33.92, 50., .6, 16.8, 12.3                 # the low hall
BEHIND = [(38.5, 16.803), (54.705, 16.803), (54.705, 12.7), (64.9, 12.7), (64.9, 22.8), (38.5, 22.8)]
STONE, SHADE, GREY, GRANITE, BROWN, FRAME, DARK, UMBER = [lin(h) for h in ('b5aca1', 'a39a90', '85868a', '77787a', '86684a', '6f7476', '3a3c3e', '4a4340')]
AQUA, TEAL = np.array([.055, .235, .235]), np.array([.018, .085, .090])
r = np.random.default_rng(3)
S = lambda k: S0 + H*k
Q = lambda k: Q0 + H*k


def plates(s, u0, u1, z0, z1, holes=(), wide=2.4, high=1.545, foot=S0, tone=STONE, o0=-.4):
    """A wall of stone plates: the wall itself, and thin dark joints on it. holes: (u0, u1, z0, z1)."""
    H_ = np.array(holes, float).reshape(-1, 4); U = np.unique(np.round(np.r_[u0, u1, H_[:, :2].ravel()], 4)); U = U[(U >= u0 - 1e-6) & (U <= u1 + 1e-6)]
    for a, c in zip(U[:-1], U[1:]):
        z = z0
        for f, g in sorted((h[2], h[3]) for h in H_ if h[0] < c - 1e-4 and h[1] > a + 1e-4):
            if f - z > .002: s.box(a, c, o0, 0., z, f, 'HeroStone', tone)
            z = max(z, g)
        if z1 - z > .002: s.box(a, c, o0, 0., z, z1, 'HeroStone', tone)
    w = .011; n = max(1, int(round((u1 - u0)/wide)))
    def cut(a, c, lines):                                        # pieces of a..c outside the holes
        for f, g in sorted(lines):
            if f > a + .02: yield a, min(f, c)
            a = max(a, g)
            if a >= c: return
        if c - a > .02: yield a, c
    A, B_, F, G = [], [], [], []
    for z in np.arange(foot + high*np.ceil((max(z0, ZG) - foot)/high), z1 - .05, high):
        if z < z0 + .05: continue
        for a, c in cut(u0, u1, [(h[0], h[1]) for h in H_ if h[2] < z + w and h[3] > z - w]): A.append(a); B_.append(c); F.append(z - w); G.append(z + w)
    for u in np.linspace(u0, u1, n + 1)[1:-1]:
        for f, g in cut(max(z0, ZG - .5), z1, [(h[2], h[3]) for h in H_ if h[0] < u + w and h[1] > u - w]): A.append(u - w); B_.append(u + w); F.append(f); G.append(g)
    if A: s.box(A, B_, .0, .005 + .002*(np.array(G) - np.array(F) > .1), F, G, 'HeroPaint', SHADE*.45, skip=(0, 1, 3, 4, 5))


def pane(s, u0, u1, z0, z1, o, tone=AQUA):
    """Glass in one flat piece for every light, each a little different."""
    U, Z = np.asarray(u0, float), np.asarray(z0, float); s.box(u0, u1, o - .03, o, z0, z1, 'Glazing', tone*(1 + .13*r.normal(size=(len(np.atleast_1d(u0)), 1))).clip(.6, 1.5) if np.ndim(u0) else tone, skip=(0, 1, 3, 4, 5))


def frames(s, u0, u1, z0, z1, o, cols, rows, tone=FRAME, bar=.07, tint=AQUA, out=.05):
    """A glass field: cols and rows are the places of the bars, ends included."""
    U, Z = np.asarray(cols, float), np.asarray(rows, float); a, f = [q.ravel() for q in np.meshgrid(U[:-1], Z[:-1])]; c, g = [q.ravel() for q in np.meshgrid(U[1:], Z[1:])]; pane(s, a, c, f, g, o, tint)
    d = bar/2; s.box(np.r_[U[0], U[1:-1] - d, U[-1] - bar], np.r_[U[0] + bar, U[1:-1] + d, U[-1]], o - .02, o + out, Z[0], Z[-1], 'HeroPaint', tone, skip=(0, 1, 4)); zs = np.r_[Z[0], Z[1:-1] - d, Z[-1] - bar]; s.box(U[0] + bar, U[-1] - bar, o - .02, o + out - .008, zs, zs + bar, 'HeroPaint', tone, skip=(3, 4, 5))


def corner(s, u0, u1, k, tint=AQUA):
    """The glass field of a corner on floor k: two lights above, a band with three rails below."""
    f, g = S(k), S(k) + SH; m = (u0 + u1)/2; frames(s, u0, u1, f, g, -.10, [u0, m, u1] if u1 - u0 > 1.5 else [u0, u1], [f, f + 1.18, g], tint=tint); s.box(u0 + .07, u1 - .07, -.045, -.02, [f + .34, f + .70], [f + .385, f + .745], 'HeroPaint', FRAME, skip=(3, 4, 5))


def window(s, u0, u1, f, g, lights=2, o=-.34, tint=TEAL): frames(s, u0, u1, f, g, o, np.linspace(u0, u1, lights + 1), [f, g], tint=tint)


def front():
    """To the avenue: ten columns of wide openings with a stone post in the middle, three rows of close posts above, a prow with the name, a glass hall below."""
    s = Side((XW, 0), (XE, 0)); u = lambda x: x - XW; cen = [XE - .87*PITCH - PITCH*i for i in range(10)]; cols = [(x - 2.35, x + 2.35) for x in cen]; rows = [(Q(k), Q(k) + 2.02) for k in range(-2, 3)]; holes = [(u(p), u(q), f, g) for p, q in cols for f, g in rows]
    e0, e1, w0, w1 = u(32.25), u(33.62), .45, 1.95; mid = (u(cen[8] - 3.0), u(cen[8] + 3.0)); part = [(w1 + .3, mid[0] - .25), (mid[0] + .25, mid[1] - .25), (mid[1] + .25, e0 - .3)]
    rib = [(S(3) + 1.35, S(3) + SH), (S(4) + .9, S(4) + SH), (S(5), S(5) + SH)]; holes += [(p, q, f, g) for p, q in part for f, g in rib] + [(p, q, S(k), S(k) + SH) for p, q in ((w0, w1), (e0, e1)) for k in range(6)] + [(w0, w1, 0., 11.)]
    bays = [(-16.6, -11.5), (-9.1, -2.6), (-.6, 5.1), (7.5, 12.2), (13.1, 22.5), (24.6, 33.0)]; holes += [(u(p), u(q), -.4, 5.3) for p, q in bays] + [(u(DOOR[0]), u(DOOR[1]), ZG, 5.3)]
    plates(s, .4, u(XE), DEEP, BAND, holes, wide=PITCH/3)
    for i, (p, q, f, g) in enumerate(holes[:50]):
        m = (p + q)/2; w = .6 if i//5 == 8 else .2; j = .006                      # the deep sides of the opening are dark, the post is stone
        frames(s, p, q, f, g, -.36, [p, m, q], [f, g], tint=TEAL*.8); s.box([p, q - j], [p + j, q], -.30, -.004, f, g, 'HeroPaint', UMBER, skip=(0, 1, 4)); s.box(p + j, q - j, -.30, -.004, [f, g - j], [f + j, g], 'HeroPaint', UMBER, skip=(3, 4, 5))
        s.box(m - w, m + w, -.34, -.10, f + j, g - j, 'HeroStone', STONE*.72, skip=(0, 1, 4)); s.box([p + .03, m + w + .02], [m - w - .02, q - .03], -.24, -.21, f + .42, f + .45, 'HeroMetal', FRAME*.8, skip=(3, 4, 5))
    for p, q in part:
        n = max(2, int(round((q - p)/(PITCH/6)))); U = np.linspace(p, q, n + 1)
        for i, (f, g) in enumerate(rib):
            low = f + (.0, .55, .95)[i]; frames(s, p, q, f, g, -.36, U[::2] if n % 2 == 0 else [p, q], [f, g], tint=TEAL)
            s.box(U[1:-1] - .22, U[1:-1] + .22, -.33, -.03, low, g, 'HeroStone', STONE, skip=(1, 4))
            if i: z = np.linspace(f + .16, low - .06, i + 1); s.box(p + .01, q - .01, -.16, -.10, z, z + .06, 'HeroPaint', FRAME*1.3, skip=(3, 4, 5))
    for k in range(6): corner(s, w0, w1, k); corner(s, e0, e1, k)
    frames(s, w0, w1, 0., 11., -.12, [w0, (w0 + w1)/2, w1], [0., 1.9, 3.7, 5.5, 7.3, 9.15, 11.], tint=AQUA*.75)
    for i, (p, q) in enumerate(bays): m = max(3, int(round((q - p)/1.05))); frames(s, u(p), u(q), -.4, 5.3, -.18 if i > 3 else -.75, np.linspace(u(p), u(q), m + 1), [-.4, .62, 1.75, 3.45, 5.3], tint=TEAL*1.25 if i > 3 else TEAL*.8)
    s.box([.02, u(-16.3)], [u(-29.3), u(33.6)], .0, .9, DEEP, .35, 'HeroStep', GRANITE); s.box([.6, u(-16.1)], [u(-29.5), u(24.)], .12, .78, .35, .95, 'HeroLeaf', lin('2f3d24'), skip=(0,))
    entrance()
    # the prow: the plain band swings out over the avenue and carries the name
    b.prism(prow(), BAND - 2.3, BAND - .012, 'HeroStone', STONE*1.02, below=True)
    letters('RADISSON HOTEL', 1.0, 9.2, (PROW, -OUT - .02, BAND - 1.55), (1, 0, 0), (0, 0, 1), (0, -1, 0))


def entrance():
    """The way in under the prow: the glass stands back in a V, a thin steel roof reaches over the pavement."""
    x0, x1 = DOOR; m = (x0 + x1)/2; V = [(x0, .4), (m, 3.1), (x1, .4)]
    for z0, z1, mat, tone in ((DEEP, ZG + .002, 'HeroStep', GRANITE), (5.298, 5.7, 'HeroStone', SHADE*.6)): b.prism([(x0 - .1, .398), (x1 + .1, .398), (x1 + .1, 3.4), (x0 - .1, 3.4)], z0, z1, mat, tone, below=True)
    for i in (0, 1):
        s = Side(V[i], V[i + 1]); U = np.linspace(0, s.L, 6); d = U[3 - i], U[4 - i]                # the doors stand beside the middle
        frames(s, 0., s.L, ZG, 5.3, -.01, U, [ZG, 1.35, 3.3, 5.3], tint=TEAL*.9); c = sum(d)/2; s.box([d[0] + .06, c - .05, d[1] - .13], [d[0] + .13, c + .05, d[1] - .06], .03, .075, ZG + .01, 1.33, 'HeroMetal', FRAME*.6); s.box([c - .16, c + .12], [c - .12, c + .16], .075, .12, .0, .5, 'HeroMetal', GREY*1.4)
    b.box(x0 - .7, x1 + .2, -2.6, -.003, 2.15, 2.75, 'HeroMetal', GREY); b.box(x0 - .74, x1 + .24, -2.64, -.003, 2.752, 2.82, 'HeroMetal', GREY*1.35); b.box(x0 + .8, x1 - .8, -1.4, -1.1, 2.12, 2.149, 'Lamp', (.9, .85, .7), skip=(1,))
    q = np.arange(8)*np.pi/4
    for x in (-14.6, -13.2, -11.8): b.prism([(x + .06*np.cos(k), -1.6 + .06*np.sin(k)) for k in q], -1.6, 8.4, 'HeroMetal', GREY*1.5)


def prow():
    """Seen from above: a flat arch of thirteen points, its back in the wall."""
    x = np.linspace(PROW - 9.9, PROW + 9.9, 15); y = -OUT*np.minimum(1., 1.32*(1 - ((x - PROW)/9.9)**2)); return [(p, q) for p, q in zip(x, y)] + [(PROW + 9.9, .2), (PROW - 9.9, .2)]


def letters(text, high, wide, at, run, up, out):
    """Plain raised letters, at most `wide` long, their middle at `at`."""
    V, F = fonttext.shape(text); n = np.ptp(V[:, 0])*high; k = min(1., wide/n); at, run, up, out = [np.array(q, float) for q in (at, run, up, out)]; P = at + V[:, :1]*high*k*run + V[:, 1:2]*high*k*up + V[:, 2:]*.24*out
    q = P[F]; g = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); l = np.linalg.norm(g, axis=1); ok = l > 1e-10; q, g = q[ok], g[ok]/l[ok][:, None]; put('Lamp', q.reshape(-1, 3), np.repeat(g, 3, 0), np.arange(3*len(q)).reshape(-1, 3), np.zeros((3*len(q), 2)), np.tile(lin('27418f'), (3*len(q), 1)))


def west():
    """The end to the side street: one column of windows, glass at both corners, two tall strips below, the upright name."""
    s = Side((XW, YN), (XW, 0)); u = lambda y: YN - y; k6 = range(6); wa, wb = u(10.2), u(7.36); ra, rb = u(2.07), u(.34); ca, cb = u(17.55), u(15.27); W = [(13.36 + H*k, 14.73 + H*k) for k in k6]
    holes = [(wa, wb, f, g) for f, g in W] + [(ca, cb, S(k), S(k) + SH) for k in k6] + [(ra, rb, S(k), S(k) + SH) for k in k6] + [(wa, wb, .0, 11.), (ra, rb, 0., 11.)]
    plates(s, .4, s.L, DEEP, BAND, holes, wide=2.33)
    for f, g in W: window(s, wa, wb, f, g, 2, o=-.36, tint=AQUA*.8)
    for k in k6: corner(s, ca, cb, k); corner(s, ra, rb, k)
    for a, c in ((wa, wb), (ra, rb)): frames(s, a, c, 0., 11., -.12, [a, (a + c)/2, c], [0., 1.9, 3.7, 5.5, 7.3, 9.15, 11.], tint=AQUA*.75)
    # the name runs upwards
    letters('RADISSON HOTEL', .92, 12.4, (XW - .20, 4.25, 21.7), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    s.box([u(4.9), u(4.55)], [u(4.85), u(4.5)], 0., .1, 15.4, 28., 'HeroMetal', FRAME)
    s.box(.3, s.L - .02, .0, 1.5, DEEP, .0, 'HeroStep', GRANITE); s.box(.45, s.L - .12, 1.0, 1.4, 0., .55, 'HeroLeaf', lin('2f3d24'), skip=(0,))


def east():
    """The other end hangs over the low hall: a stack of glass at the front corner, windows behind it."""
    s = Side((XE, 0), (XE, YN)); holes = [(.46, 2.74, S(k), S(k) + SH) for k in range(6)] + [(11.4, 14.2, S(k) + .9, S(k) + SH) for k in range(1, 6)]; plates(s, .4, s.L, S0 - .35, S(5) + SH, holes, wide=1.79, tone=SHADE*.8); plates(s, .4, s.L, S(5) + SH, BAND, wide=1.79)
    for k in range(6): corner(s, .46, 2.74, k, tint=TEAL*1.2)
    for a, c, f, g in holes[6:]: window(s, a, c, f, g, 2)
    s.box(.4, s.L, -.4, -.002, DEEP, S0 - .35, 'HeroStone', SHADE)


def back():
    """The long side to the yard: bands of stone and glass, two rows of lights on every floor."""
    s = Side((XE, YN), (XW, YN)); L = s.L; n = 56; a, c = .45, L - .45; z = [(S(k), S(k) + 2.64) for k in range(6)]; low = [(S(k), S(k) + 2.64) for k in (-2, -1)]; e = XE - PX - .3
    plates(s, .4, L - .0, S0 - .35, BAND, [(a, c, f, g) for f, g in z], wide=L/28); plates(s, .4, XE - PX, DEEP, S0 - .35, [(a, e, f, g) for f, g in low], wide=2.4); U = np.linspace(a, c, n + 1)
    for f, g in z: frames(s, a, c, f, g, -.10, U, [f, f + 1.38, g], tone=STONE*.62, bar=.05, out=.04)
    m = 34
    for f, g in low: frames(s, a, e, f, g, -.10, np.linspace(a, e, m + 1), [f, f + 1.38, g], tone=STONE*.62, bar=.05, out=.04)
    s.box(XE - PX, L, -.4, 0., DEEP, S0 - .35, 'HeroStone', STONE)


def crown():
    """The top floor stands back all round under a wide roof plate."""
    ring = [(XW, 0), (XE, 0), (XE, YN), (XW, YN)]; b.prism([(x*(1 - .004), y + .05 if y < 9 else y - .05) for x, y in ring], BAND - .3, BAND + .001, 'HeroStone', SHADE)
    p = [(-31.4, 2.4), (31.5, 2.4), (31.5, 15.9), (-31.4, 15.9)]
    for i in range(4):
        w = Side(p[i], p[(i + 1) % 4]); m = max(2, int(round(w.L/4.4))); u = np.linspace(0, w.L, m + 1); h = [(x + 1.45, y - .3, BAND + .45, ROOF0 - .25) for x, y in zip(u[:-1], u[1:])]; w2 = w.part(.0, w.L)
        t.wall(w2, 0. if i % 2 else .3, w.L if i % 2 else w.L - .3, BAND, ROOF0, [((x + y)/2, y - x, f, g, 0) for x, y, f, g in h], -.3, 0., 'HeroStone', STONE*.95)
        for x, y, f, g in h: s = w2; frames(s, x, y, f, g, -.2, [x, (x + y)/2, y], [f, g], tint=TEAL*.6)
    b.box(XW - .02, XE + .02, -.02, YN + .02, ROOF0, ROOF, 'HeroStone', STONE); b.box(XW + .3, XE - .3, .3, YN - .3, ROOF, ROOF + .012, 'HeroRoof', lin('77797a'))
    x = np.arange(XW + 2.4, XE - 1, 2.427); w = .011; b.box(x - w, x + w, -.026, -.02, ROOF0, ROOF, 'HeroPaint', SHADE*.45, skip=(0, 1)); b.box([-12., 6.], [-4., 12.], 6., 12., ROOF + .012, [ROOF + 1.9, ROOF + 1.5], 'HeroMetal', SHADE, skip=(0,))


def wing():
    """Two floors over the driveway, on round and square posts; its wall runs on from the end of the tower."""
    s = Side((XW, PY), (XW, YN)); u = lambda y: PY - y; win = [(u(23.2), u(19.2)), (u(27.7), u(23.8)), (u(32.35), u(28.4)), (u(35.3), u(33.0))]; plates(s, 0, s.L, 6.4, PT, [(a, c, 8.92, 10.82) for a, c in win], wide=2.2)
    for a, c in win: window(s, a, c, 8.92, 10.82, 2, o=-.55, tint=AQUA)
    s.box(.004, s.L, -.6, -.22, 5.253, 6.4, 'HeroStone', STONE*.95); n = Side((PX, PY), (XW, PY)); z = [(8.92, 10.82)]; plates(n, 0., n.L - .4, 5.25, PT, [(1.2 + 4.5*i, 5.1 + 4.5*i, 8.92, 10.82) for i in range(5)], wide=2.2)
    for i in range(5): window(n, 1.2 + 4.5*i, 5.1 + 4.5*i, 8.92, 10.82, 2, o=-.36)
    e = Side((PX, YN), (PX, PY)); plates(e, 0., e.L - .4, DEEP, PT, [], wide=2.4)
    b.box(XW + .4, PX - .4, YN + .002, PY - .4, 5.262, 5.4, 'HeroStone', SHADE*.8); b.box(XW + .4, PX - .4, YN + .002, PY - .4, PT - .5, PT - .35, 'HeroRoof', lin('77797a')); q = np.arange(16)*np.pi/8
    for x in (XW + .75, XW + 9.):
        for y in (24.7, 29.2, 33.5): b.prism([(x + .42*np.cos(k), y + .42*np.sin(k)) for k in q], DEEP, 5.26, 'HeroStone', STONE*.95)
    b.box(XW + 17., PX - .4, YN + .002, PY - .4, DEEP, 5.25, 'HeroStone', DARK)


def hall():
    """The low hall under the end of the tower, with the canopy to the avenue."""
    s = Side((AX0, AY), (AX, AY)); u = lambda x: x - AX0; win = [(u(35.2), u(42.1)), (u(44.2), u(49.4))]; rows = [(3.95, 6.55, 3), (8.65, 10.42, 2)]; hole = [(a, c, f, g) for a, c in win for f, g, _ in rows] + [(u(35.2), u(42.1), -.5, 2.3), (u(44.2), u(49.0), -.5, 2.3)]
    plates(s, 0, u(AX), DEEP, AT, hole, wide=2.0, foot=AT, tone=STONE*.93)
    for (a, c), m in zip(win, (5, 4)):
        for f, g, k in rows: frames(s, a, c, f, g, -.12, np.linspace(a, c, m + 1), np.linspace(f, g, k + 1), tint=AQUA*1.1, tone=DARK)
    for a, c, f, g in hole[4:]: frames(s, a, c, f, g, -.3, np.linspace(a, c, 5), [f, 1.6, g], tint=TEAL*.8, tone=DARK)
    e = Side((AX, AY), (AX, AB)); plates(e, .4, e.L, DEEP, AT, [], wide=2.4, foot=AT, tone=SHADE*.75); n = Side((AX, AB), (AX0, AB)); plates(n, .4, n.L, DEEP, AT, [], wide=2.4, foot=AT)
    b.box(AX0 + .01, AX - .4, AY + .4, AB - .4, AT - .5, AT - .3, 'HeroRoof', lin('77797a')); b.box(AX + .002, 54.7, 3.4, AB - .1, DEEP, AT - .9, 'HeroStone', SHADE*.8); b.prism(BEHIND, DEEP, AT - .95, 'HeroStone', SHADE*.85)
    # the canopy, its two granite posts and the walls round it
    x0, x1, y0, y1, z0, z1 = 37.6, 49.5, -3.45, -.45, 2.35, 3.78; b.box(x0, x1, y0, y1, z0, z1, 'HeroMetal', GREY); b.box(x0 + .5, x1 + .55, y1, AY - .002, z0 - .12, z1 - .16, 'HeroMetal', GREY*.96)
    c = Side((x1, y0), (x1, y1)); f = Side((x0, y0), (x1, y0)); w = .012
    for q, L, st in ((c, c.L, (.95, 1.9)), (f, f.L, tuple(np.arange(1.7, 11.5, 1.7)))): q.box(np.array(st) - w, np.array(st) + w, 0., .006, z0, z1, 'HeroPaint', STONE, skip=(0, 1, 4)); q.box(0.01, L - .01, 0., .004, [z0 + .42, z0 + .95], [z0 + .444, z0 + .974], 'HeroPaint', STONE, skip=(3, 4, 5))
    b.box([48.1, 40.2], [48.95, 41.05], -3.0, -2.15, DEEP, z0 + .001, 'HeroStep', GRANITE); b.box(44.6, 54.6, -1.9, AY - .012, DEEP, .1, 'HeroStep', BROWN); b.box(44.8, 54.4, -1.7, AY - .1, .1, .5, 'HeroLeaf', lin('2f3d24'), skip=(0,)); b.box(33.65, 44.6, -.5, AY - .013, DEEP, -.5, 'HeroStep', GRANITE)
    b.box(x0 + 1., x1 - 1., -2.2, -1.9, z0 - .03, z0 - .001, 'Lamp', (.9, .85, .7), skip=(1,))


def lay():
    global r
    r = np.random.default_rng(3); front(); west(); east(); back(); crown(); wing(); hall()


def outline(): return [[(XW, 0), (XE, 0), (XE, AY), (AX, AY), (AX, 3.4), (54.7, 3.4), (54.7, 12.7), (64.9, 12.7), (64.9, 22.8), (38.5, 22.8), (38.5, AB), (XE, AB), (XE, YN), (PX, YN), (PX, PY), (XW, PY)]]


def hull():
    mason.hull.clear(); p = mason.hull_prism; bx = lambda x0, x1, y0, y1, z0, z1: p([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    bx(XW, XE, 0, YN, DEEP, ROOF); p(prow(), BAND - 2.3, BAND); bx(XW, PX, YN, PY, 5.25, PT); bx(XW + 17, PX, YN, PY, DEEP, 5.25); bx(AX0, AX, AY, AB, DEEP, AT); bx(AX, 54.7, 3.4, AB, DEEP, AT - .9)
    bx(38.5, 54.7, AB, 22.8, DEEP, AT - .95); bx(54.7, 64.9, 12.7, 22.8, DEEP, AT - .95); bx(-28.9, -17.1, -2.6, 0, 2.15, 2.8); bx(37.6, 49.5, -3.45, AY, 2.3, 3.78); bx(48.1, 48.95, -3.0, -2.15, DEEP, 2.35); bx(40.2, 41.05, -3.0, -2.15, DEEP, 2.35); bx(44.6, 54.6, -1.9, AY, DEEP, .5); bx(XW - 1.5, XW, 0, YN, DEEP, .55)
    for x in (XW + .75, XW + 9.):
        for y in (24.7, 29.2, 33.5): bx(x - .42, x + .42, y - .42, y + .42, DEEP, 5.26)
