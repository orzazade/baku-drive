"""The house above the terrace: the two halves of the metal roof with their ribs, the skylight between them, the plated edge and its underside, the glass wall and the entrance boxes."""
import numpy as np
import shape as sh, way
import curtain as cw
from curtain import lay, unit
from mason import quads

METAL, LIP, PLATE = np.array([.60, .605, .60]), np.array([.66, .665, .67]), np.array([.375, .385, .39]); UNDER, DARK = np.array([.33, .335, .34]), np.array([.018, .020, .022])
FRAME, BAR = np.array([.33, .345, .35]), np.array([.045, .05, .055]); SIDE = np.array([.62, .63, .63])
ACROSS = 24                                        # panes in one picture of the hall behind the glass


def sheet(mat, P, out, tone, size=1., smooth=False, uv=None):
    """Quads over a grid of points (n, m, 3); out: roughly where the outside is, one direction or one for each quad."""
    P = np.asarray(P, float); n, m = P.shape[:2]; Q = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3); g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); o = np.broadcast_to(np.asarray(out, float), (n - 1, m - 1, 3)).reshape(-1, 3); flip = (g*o).sum(1) < 0; g[flip] *= -1; g = unit(g)
    if uv is None: a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, m//2], axis=0), axis=1))]); b = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[n//2], axis=0), axis=1))]); uv = np.stack(np.meshgrid(a, b, indexing='ij'), -1)/size
    U = np.stack([uv[:-1, :-1], uv[1:, :-1], uv[1:, 1:], uv[:-1, 1:]], 2).reshape(-1, 4, 2); N = np.repeat(g[:, None], 4, 1)
    if smooth:
        G = g.reshape(n - 1, m - 1, 3); W = np.zeros((n, m, 3)); W[:-1, :-1] += G; W[1:, :-1] += G; W[1:, 1:] += G; W[:-1, 1:] += G; W = unit(W); N = np.stack([W[:-1, :-1], W[1:, :-1], W[1:, 1:], W[:-1, 1:]], 2).reshape(-1, 4, 3)
    ok = np.linalg.norm(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]), axis=1) > 1e-7; tone = np.asarray(tone, float); tone = np.repeat(np.broadcast_to(tone, (n - 1, m - 1, 3)).reshape(-1, 3)[ok], 4, 0); lay(mat, Q[ok].reshape(-1, 3), N[ok].reshape(-1, 3), quads(int(ok.sum())), U[ok].reshape(-1, 2), np.clip(tone, 0, 1))


def plates(mat, P, out, tone, even, gap=.007, size=1.):
    """One flat plate for each field of a grid, with an open joint round it."""
    P = np.asarray(P, float); n, m = P.shape[:2]; Q = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2); u, v = unit(Q[..., 1, :] - Q[..., 0, :]), unit(Q[..., 3, :] - Q[..., 0, :]); u2, v2 = unit(Q[..., 2, :] - Q[..., 3, :]), unit(Q[..., 2, :] - Q[..., 1, :]); Q = np.stack([Q[..., 0, :] + gap*(u + v), Q[..., 1, :] + gap*(v2 - u), Q[..., 2, :] - gap*(u2 + v2), Q[..., 3, :] + gap*(u2 - v)], 2).reshape(-1, 4, 3)
    g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); o = np.broadcast_to(np.asarray(out, float), (n - 1, m - 1, 3)).reshape(-1, 3); g[(g*o).sum(1) < 0] *= -1; r = cw.rng; k = len(Q); g = unit(unit(g) + r.normal(0, .003, (k, 3))); L = np.linalg.norm(Q[:, 1] - Q[:, 0], axis=1); H = np.linalg.norm(Q[:, 3] - Q[:, 0], axis=1); z = 0*L
    uv = np.stack([np.stack([z, z], 1), np.stack([L, z], 1), np.stack([L, H], 1), np.stack([z, H], 1)], 1)/size + r.random((k, 1, 2))*5; c = np.broadcast_to(np.asarray(tone, float), (n - 1, m - 1, 3)).reshape(-1, 3)*(1 + even*r.normal(size=(k, 1))); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(k), uv.reshape(-1, 2), np.clip(np.repeat(c, 4, 0), 0, 1))


def turned(P, back): P = np.array(P, float); P[..., 1] *= -1 if back else 1; return P
def shell(x, f):
    """The metal skin of the front half: x along the hall, f from the skylight (0) to the bright lip (1)."""
    q = np.interp(x, X_LIP, T_RIM); y1 = np.interp(q, T_RIM, L_RIM[:, 1]); xe = np.interp(q, T_RIM, E_RIM[:, 0]); y = -sh.SLOT + (y1 + sh.SLOT)*f; z0, z1 = sh.crest(x), sh.eave(xe) + .40; return np.stack([x + 0*f, y, z0 - (z0 - z1)*np.abs(f)**1.3], -1)
T_RIM, E_RIM, L_RIM, N_RIM = sh.rim(2400); X_LIP = L_RIM[:, 0]


def roof():
    r = cw.rng; x1 = float(X_LIP[-1]) - .02; n = int(2*x1/sh.RIB); X = np.linspace(-x1, x1, n + 1); F = np.linspace(0, 1, 15)
    for back in (0, 1):
        up = np.array([0, 0, 1.]); P = shell(X[:, None], F[None]); tone = METAL*(1 + .03*r.normal(size=(n, 1, 1)) + .025*r.normal(size=(n, 14, 1))); sheet('HeroRoof', turned(P, back), up, tone, 4., True)
        # raised ribs across the hall, and the toothed end of the sheets over the lip
        for w0, w1, h in ((-.022, .022, .055),):
            a, b = P + [w0, 0, 0], P + [w1, 0, 0]; u = np.array([0, 0, h]); s = lambda A, B, o, c: strips('HeroRoof', turned(A, back), turned(B, back), o, c); s(a + u, b + u, [0, 0, 1.], METAL*1.02); s(a - .02*up, a + u, [-1., 0, .1], METAL*.8); s(b - .02*up, b + u, [1., 0, .1], METAL*.8); i = np.stack([a[:, -1], b[:, -1]], 1); s(i - .03*up, i + u, [0, 1. if back else -1., 0], METAL*.7)
        e = P[:, -1]; sheet('HeroRoof', turned(np.stack([e - [0, 0, .30], e], 1), back), [0, 1 if back else -1, 0], METAL*.7, 4.)
        t, E, L, N = sh.rim(marks()); z = sh.eave(E[:, 0]); lip = np.stack([np.column_stack([L, z + .29]) + np.column_stack([N*-.25, 0*z + .04]), np.column_stack([E - .34*N, z + .15]), np.column_stack([E - .10*N, z + .03]), np.column_stack([E, z - .07]), np.column_stack([E - .05*N, z - .075])], 1); lip[:, 0, 1] = np.minimum(lip[:, 0, 1], -sh.SLOT); sheet('HeroRoof', turned(lip, back), [0, .5 if back else -.5, 1.], LIP, 4., True)
        edge(back)
        # the white wall down to the skylight and on to the tips; its dark coping
        T = float(sh.TIP); x = np.unique(np.concatenate([np.linspace(-T, T, 77), [-sh.END, sh.END]])); g = sh.GLASS[0]*np.sqrt(1 - (sh.SLOT/sh.GLASS[1])**2); low = np.where(np.abs(x) < g, sh.crest(x) - sh.sunk(x) - .35, 0); a = np.abs(x) >= g; low[a] = np.interp(np.abs(x[a]), [g, T], [8.05, sh.eave(T) - sh.fascia(T)]) - np.minimum(.30, .12 + .5*(T - np.abs(x[a]))); low = np.minimum(low, sh.crest(x) - .05); y = -sh.SLOT
        P = np.stack([np.column_stack([x, 0*x + y, low]), np.column_stack([x, 0*x + y, sh.crest(x) + .02])], 1); o = [0, -1. if back else 1., 0]; plates('HeroPlate', turned(P + [0, .015, 0], back), o, SIDE, .03, .006, 2.4); sheet('HeroPlate', turned(P, back), o, DARK, 2.4)
        for far in (x < 2 - g, x > g - 2): sheet('HeroPlate', turned(P[far] - [0, .03, 0], back), -np.array(o), DARK, 2.4)      # beyond the glass one can look at its back from below
        c = np.stack([np.column_stack([x, y + dy + 0*x, sh.crest(x) + dz]) for dy, dz in ((.05, -.05), (.05, .10), (-.16, .10), (-.16, -.05), (.05, -.05))], 1)
        for i, o in enumerate(([0, 1., 0], [0, 0, 1.], [0, -1., 0], [0, 0, -1.])): sheet('HeroFrame', turned(c[:, i:i + 2], back), np.array(o)*[1, -1 if back else 1, 1], BAR*1.6, 2.)
        for g in (-1, 1): nose(g, 1 if back else -1, T)
    skylight()


def nose(g, side, T):
    """A small iron shoe on each of the four sharp tips, where roof, edge and side wall run together."""
    z = float(sh.eave(T)); x = np.sort([g*(T - .55), g*(T + .07)]); y = np.sort([side*(sh.SLOT - .09), side*(sh.SLOT + .22)]); h = np.array([z - float(sh.fascia(T)) - .06, z + .12]); X = np.array([x, y, h])
    for k in range(3):
        for e in (0, 1): i, j = [q for q in range(3) if q != k]; P = np.zeros((2, 2, 3)); P[..., k] = X[k, e]; P[..., i] = X[i][:, None]; P[..., j] = X[j][None]; o = np.zeros(3); o[k] = 2*e - 1; sheet('HeroFrame', P, o, BAR*1.8, 2.)


def strips(mat, A, B, out, tone):
    """Many bands at once: A, B are (bands, points, 3)."""
    n, m = A.shape[:2]; Q = np.stack([A[:, :-1], A[:, 1:], B[:, 1:], B[:, :-1]], 2).reshape(-1, 4, 3); g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); g[(g@np.asarray(out, float)) < 0] *= -1; ok = np.linalg.norm(g, axis=1) > 1e-7; Q, g = Q[ok], unit(g[ok]); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), np.zeros((4*len(Q), 2)), tone)


def marks():
    """Where the plates of the edge meet; the lip above them has its corners at the same spots, or one looks through between the two."""
    t, E, _, _ = sh.rim(400); a = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(E, axis=0).T))]); return np.interp(np.linspace(0, 1, 97)*a[-1], a, t)


def edge(back):
    """The grey plated edge, two plates high, and the wide plated underside up to the glass."""
    t, E, L, N = sh.rim(marks()); z = sh.eave(E[:, 0]); h = sh.fascia(E[:, 0]); B = E - .9*N; B[:, 1] = np.minimum(B[:, 1], -sh.SLOT)
    G = sh.inner(t); F = [np.column_stack([E + (B - E)*f, z - .07 - (h - .07)*f]) for f in (0, .47, 1)]; P = np.stack(F, 1); o = np.concatenate([N, 0*N[:, :1] - .3], 1)[:-1, None]; down = np.array([0, 0, -1.]); m = np.array([1, -1 if back else 1, 1])
    plates('HeroPlate', turned(P, back), o*m, PLATE, .035, .010, 2.4); inn = P - o_pad(o, .03); sheet('HeroPlate', turned(inn, back), o*m, DARK, 2.4)
    b0, g0 = np.column_stack([B, z - h]), np.column_stack([G, sh.glass_top(E[:, 0]) + .02]); k = np.linspace(0, 1, 6)[None, :, None]; P = b0[:, None]*(1 - k) + g0[:, None]*k; plates('HeroPlate', turned(P, back), down, UNDER, .03, .007, 2.4); sheet('HeroPlate', turned(P + [0, 0, .035], back), down, DARK, 2.4)


def o_pad(o, d): o = unit(np.concatenate([o, o[-1:]], 0)); return o*d


def skylight():
    """Glass with solar cells between the two halves, in long fields, and the flat canopy at both ends."""
    n = 116; x = np.linspace(-sh.END, sh.END, n + 1); y = np.linspace(-sh.SLOT + .02, sh.SLOT - .02, 9); z = sh.crest(x) - sh.sunk(x); r = cw.rng; Q = np.stack([x[:, None] + 0*y, 0*x[:, None] + y, z[:, None] + 0*y], -1); uv = np.stack(np.meshgrid(np.arange(n + 1)/4., np.arange(9)/2., indexing='ij'), -1)
    sheet('HeroSky', Q, [0, 0, 1.], 1 + .05*r.normal(size=(n, 8, 1)) + np.zeros(3), uv=uv)
    line = way.Way(np.array([[0., -sh.SLOT], [0., sh.SLOT]]))          # not used for height; the bars follow the crest
    for w, h, k in ((.03, .035, np.arange(1, n)), (.11, .10, np.arange(0, n + 1, 10))):
        a, b = x[k], z[k]; slope = np.gradient(z, x)[k]; A = np.stack([np.stack([a - w, 0*a + s, b - slope*w + d], 1) for s, d in ((y[0], -.02), (y[-1], -.02))], 1); B = A + [2*w, 0, 0]; B[..., 2] += (2*slope*w)[:, None]; u = np.array([0, 0, h + .02]); strips('HeroFrame', A + u, B + u, [0, 0, 1.], FRAME*.9); strips('HeroFrame', A, A + u, [-1., 0, 0], FRAME*.7); strips('HeroFrame', B, B + u, [1., 0, 0], FRAME*.7)
    for v in y[1:-1]: P = np.stack([np.column_stack([x, 0*x + v + d, z + e]) for d, e in ((-.03, -.02), (-.03, .031), (.03, .031), (.03, -.02))], 1); [sheet('HeroFrame', P[:, i:i + 2], o, FRAME*c, 2.) for i, (o, c) in enumerate((([0, -1., 0], .7), ([0, 0, 1.], .9), ([0, 1., 0], .7)))]
    for g in (-1, 1):
        top, low = float(z[-1]) + .02, 8.18; e = g*(sh.END + .02); v = np.linspace(-sh.SLOT + .02, sh.SLOT - .02, 9)
        P = np.stack([np.column_stack([0*v + e, v, 0*v + h]) for h in (low, top)], 1); plates('HeroPlate', P, [g, 0, 0], SIDE, .02, .006, 2.4); P[:, 1, 2] += .06; sheet('HeroPlate', P - [g*.03, 0, 0], [g, 0, 0], DARK, 2.4)
        q = np.array([g*76., g*79.7, g*83.4, g*sh.END + g*.02]); P = np.stack([np.column_stack([0*v + a, v, 0*v + low]) for a in q], 1); plates('HeroPlate', P, [0, 0, -1.], SIDE*.85, .02, .006, 2.4); sheet('HeroPlate', P + [0, 0, .03], [0, 0, -1.], DARK, 2.4)
        P = np.stack([np.column_stack([0*v + g*sh.END + d*g, v, 0*v + top + h]) for d, h in ((.03, 0), (.03, .08), (-.2, .08), (-.2, -.02))], 1); [sheet('HeroFrame', P[:, i:i + 2], o, FRAME, 2.) for i, o in enumerate(([g, 0, 0], [0, 0, 1.], [-g, 0, 0]))]


def glass():
    """The tall glass wall: posts every 1.3 m from the terrace to the roof, joints that step from pane to pane, and the lines of the storeys drawn through."""
    w, r = sh.glass, cw.rng; n = int(round(w.long/sh.PANE)); step = w.long/n; k = np.arange(n); S = np.arange(n + 1)*step; p = w.at(S); T = sh.glass_top_at(p[:, 0], p[:, 1]); half = sh.PORTAL; base = sh.FLOOR - .1; rows = []
    for i in k:
        top = min(T[i], T[i + 1]); joints = list(np.arange(base + .9 + (i*3 % 5)*.58, top, 2.9)) + list(sh.LINES); z = [base]
        for j in sorted(joints):
            if j - z[-1] > (.45 if j in sh.LINES else .7) and j < top - .35 and (j in sh.LINES or min(abs(j - q) for q in sh.LINES) > .5): z.append(j)
        rows += [(i, a, b, 0) for a, b in zip(z[:-1], z[1:])] + [(i, z[-1], None, 1)]
    i = np.array([q[0] for q in rows]); a = np.array([q[1] for q in rows]); end = np.array([q[3] for q in rows], bool); b0 = np.where(end, T[i], [q[2] or 0 for q in rows]); b1 = np.where(end, T[i + 1], b0); m = len(i); Q = np.stack([w.at(S[i], a), w.at(S[i + 1], a), w.at(S[i + 1], b1), w.at(S[i], b0)], 1); o = w.out(S[i] + step/2)
    u, up = unit(Q[:, 1] - Q[:, 0]), np.array([0, 0, 1.]); tilt, bow = r.normal(0, .0075, (m, 2)), r.normal(0, .006, (m, 2)); N = np.stack([unit(o + u*(tilt[:, :1] + sx*bow[:, :1]) + up*(tilt[:, 1:] + sy*bow[:, 1:])) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)
    U = np.stack([i, i + 1, i + 1, i], 1)/ACROSS; V = np.stack([a, a, b1, b0], 1); c = np.clip(r.normal(.95, .08, m), .7, 1.15)[:, None]*np.array([[.98, 1., 1.02]]); lay('HeroGlass', Q.reshape(-1, 3), N.reshape(-1, 3), quads(m), np.stack([U, (V - sh.FLOOR)/18.6], -1).reshape(-1, 2), np.repeat(c, 4, 0))
    j = ~end; way.boxes(w, S[i[j]] + .03, S[i[j] + 1] - .03, b0[j] - .022, b0[j] + .022, -.05, .035, 'HeroFrame', BAR)
    for d0, d1, h in ((-.06, .11, .028),): way.boxes(w, S[:-1] - h, S[:-1] + h, base, T[:-1] + .05, d0, d1, 'HeroFrame', FRAME, .05)
    way.boxes(w, S[:-1], S[1:], np.minimum(T[:-1], T[1:]) - .22, np.maximum(T[:-1], T[1:]) + .03, -.06, .07, 'HeroFrame', FRAME*.62)
    way.boxes(w, S[:-1], S[1:], base, sh.FLOOR + .12, -.06, .07, 'HeroFrame', FRAME*.6)
    for c in (0., w.long/2): portal(w, c)
    for x in (30., -38., 52.):                      # single doors on to the terrace
        for back in (0, 1): c = round(float(w.of(x, bool(back)))/step)*step; way.boxes(w, np.array([c, c + step/2 + .02]) + .04, np.array([c + step/2 - .02, c + step]) - .04, sh.FLOOR, sh.FLOOR + 2.35, .0, .13, 'HeroGlass', np.ones(3)*1.2, 0., 60., own=False); way.boxes(w, np.array([c - .05, c + step - .05, c + step/2 - .045]), np.array([c + .05, c + step + .05, c + step/2 + .045]), sh.FLOOR, sh.FLOOR + 2.42, .02, .19, 'HeroFrame', FRAME*1.3); way.boxes(w, c, c + step, sh.FLOOR + 2.33, sh.FLOOR + 2.43, .02, .19, 'HeroFrame', FRAME*1.3)


def portal(w, c):
    """The low box before the middle of the glass: a grey frame, dark glass set back in it, light doors."""
    a, z0, z1 = sh.PORTAL, sh.FLOOR - .05, sh.PORTAL_TOP; n = 11; q = np.linspace(-a, a, n + 1) + c; D = 1.7
    way.boxes(w, q[:-1], q[1:], z1 - .42, z1, -.1, D, 'HeroPlate', PLATE*1.35, .02, 2.4, .004); way.boxes(w, q[:-1], q[1:], z1 - .38, z1 - .04, -.12, D - .04, 'HeroFrame', DARK)
    for s in (-a, a - .42): way.boxes(w, c + s, c + s + .42, z0, z1 - .42, -.1, D, 'HeroPlate', PLATE*1.3, 0., 2.4)
    m = 20; q = np.linspace(-a + .42, a - .42, m + 1) + c; door = np.isin(np.arange(m), (3, 4, 7, 8, 11, 12, 15, 16)); way.boxes(w, q[:-1], q[1:], z0, z1 - .42, .3, .5, 'HeroGlass', np.where(door[:, None], 1.15, .8)*np.ones(3), .06, 60., own=False)
    way.boxes(w, q[1:-1] - .035, q[1:-1] + .035, z0, z1 - .42, .4, .60, 'HeroFrame', FRAME*1.2); way.boxes(w, q[:-1], q[1:], sh.FLOOR + 2.3, sh.FLOOR + 2.42, .4, .58, 'HeroFrame', FRAME*1.2)
    e = q[:-1][door]; f = q[1:][door]
    for x0, x1 in ((e + .035, e + .13), (f - .13, f - .035)): way.boxes(w, x0, x1, z0, sh.FLOOR + 2.3, .42, .56, 'HeroFrame', FRAME*1.9)
    way.boxes(w, e + .13, f - .13, sh.FLOOR + 2.16, sh.FLOOR + 2.3, .42, .56, 'HeroFrame', FRAME*1.9); way.boxes(w, e + .13, f - .13, z0, sh.FLOOR + .12, .42, .56, 'HeroFrame', FRAME*1.9)


def build(): roof(); glass()
