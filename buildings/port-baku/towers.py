"""The two office towers of glass. Tower 1: a round front to the north that stands upright, two flat sides with light fins, a narrow front to the avenue, all three bulging with the height.
Tower 2: a leaf whose front leans back over the avenue, cut off slanting, with a glass roof over the entrance. Every pane is flat and has its own room behind it."""
import numpy as np
import shape as S
from base import *

LINEY = (.56, .57, .57)
STEEL, FIN, DARKG = (.235, .25, .265), (.60, .58, .52), (.040, .046, .052)


def ribbon(P, Q, mat, tone, out): lt.sheet(np.stack([P, Q]), out, mat, tone)


class Side:
    """A face between two edges given at each height; a runs from 0 to `long`, the length at the foot."""
    def __init__(self, at, long, high, away, low=S.FOOT):
        self.long, self.at = long, at; self.face = Face(at, away, lambda a, z: high(a, z) - z, step=.08); self.away, self.high = away, high


def rows(line, storey, top, strip=.92):
    b = line + storey*np.arange(int(np.ceil((top - line)/storey))); Z0 = np.concatenate([b, b + strip]); Z1 = np.concatenate([b + strip, b + storey]); K = ['strip']*len(b) + ['room']*len(b); o = np.argsort(Z0); return Z0[o], Z1[o], [K[i] for i in o]


def shades(seed, n, spread, light, dark):
    """How light each floor is, and which rooms have their blinds down: whole groups of panes together, as people leave them."""
    r = np.random.default_rng(seed); f = r.normal(1., spread, n); f[r.random(n) < light] *= 1.13; f[r.random(n) < dark] *= .86; return f


def groups(seed, rows_, cols, few):
    """Runs of panes with light blinds, (rows, columns) of cells of the picture or -1."""
    r = np.random.default_rng(seed); G = np.full((rows_, cols), -1)
    for k in range(rows_):
        i = 0
        while i < cols:
            n = int(r.integers(2, 7)); x = r.random()
            if x < few: G[k, i:i + n] = r.integers(12, 20)
            elif x < few + .02: G[k, i:i + n] = 20
            i += n
    return G


def skin_of(s, tone, seed, wide, line, storey, top, fins=None, few=.22, skip=None, strip=.92, even=.03, ledge=.035):
    A = np.linspace(0, s.long, round(s.long/wide) + 1); Z0, Z1, K = rows(line, storey, top, strip); n = len(Z0)//2 + 1; f = shades(seed, n, .025, .12, .12); G = groups(seed + 1, n, len(A), few)
    def cell(i, j, c): g = G[j//2, i]; room = np.array(K)[j] == 'room'; return np.where(room & (g >= 0), g, np.where(room, c % 12, c))
    lt.panes(s.face, A, Z0, Z1, kind=K, tone=tone, tilt=.0012, bow=.0024, even=even, cell=cell, pick=lambda i, j: f[j//2], skip=skip)
    lt.ledges(s.face, A, Z0[::2], .075, .045, .10, tone=DARKG, skip=skip); lt.ledges(s.face, A, Z0[1::2], .035, ledge, .10, tone=LINE, skip=skip)
    if fins: lt.uprights(s.face, A, Z0[::2], np.minimum(Z0[::2] + storey, 1e3), fins[0], fins[1], .10, tone=fins[2], skip=skip)
    else: lt.uprights(s.face, A, Z0[::2], Z0[::2] + storey, .042, .032, .10, tone=LINE, skip=skip)
    return A


def backing(s, z0, deep=.36, n=44, m=30, tone=(.012, .014, .016), mat='Dark', inner=False, off=.25, trim=0.):
    """The skin right behind the panes; inner: the inside of the wall above the roof."""
    a = np.linspace(trim, s.long - trim, m); P = []
    for h in np.linspace(0, 1, n): z = z0 + (s.high(a, 0*a) - off - z0)*h; p, N, _ = s.face.frame(a, z); P.append(p - N*deep)
    P = np.stack(P); o = s.away(P); lt.sheet(P, -o if inner else o, mat, tone); return P


def coping(s, lift=0., wide=.72, tone=STEEL, out=.09):
    """The metal edge along the top of a face."""
    a = np.linspace(0, s.long, 60); t = s.high(a, 0*a); p, N, _ = s.face.frame(a, t - .02); p = p + UP*lift; N = unit(N*[1, 1, 0]); lt.band(p, N, np.tile(UP, (60, 1)), [(-wide, -.35), (out, -.35), (out, .10), (out - .07, .14), (-wide, .14)], 2.9, .012, 'Plate', tone, .03); lt.band(p, N, np.tile(UP, (60, 1)), [(-wide + .03, -.3), (out - .03, -.3), (out - .03, .08), (-wide + .03, .08)], None, 0., 'Dark', (.03,)*3, caps=False)


def edge(P, a, b, mat='Plate', tone=STEEL, size=.16, out=.07, deep=.62):
    """The metal post along an edge P (points going up) where two faces meet; a, b: directions into the two faces."""
    a, b = [unit(np.broadcast_to(np.asarray(x, float), P.shape)) for x in (a, b)]; n = unit(-(a + b)); e = unit(np.cross(UP, n)); cw.strip(P, e, n, ((-size, size), (-deep, out)), mat=mat, tone=tone)


# --- tower 1 -----------------------------------------------------------------------------------------------------------------------------------------------------------
def tower1():
    S.use('PortBakuTower1'); T = S.T1; H, L = T['high'], T['line']; zs = np.arange(-4., H + 1.01, .5); K = S.corners1(zs)
    corner = lambda k, z: np.stack([np.interp(z, zs, K[k][:, i]) for i in (0, 1)], -1); nw, sw, se, ne = range(4); base = [K[k][8] for k in range(4)]; top = lambda a, z: np.full(np.broadcast(a, z).shape, H)
    def flat_side(p, q):
        long = float(np.hypot(*(base[q] - base[p]))); d = (base[q] - base[p])/long; o = np.array([d[1], -d[0], .0]); at = lambda a, z: np.concatenate([corner(p, z) + (corner(q, z) - corner(p, z))*(np.asarray(a)/long)[..., None], np.asarray(z, float)[..., None]], -1); return Side(at, long, top, lambda P: np.broadcast_to(o, P.shape))
    W, F, E = flat_side(nw, sw), flat_side(sw, se), flat_side(se, ne); w0, w1 = [np.unwrap([np.arctan2(*(K[k][i] - S.MID1)[::-1]) for i in range(len(zs))]) for k in (ne, nw)]; w1 = np.where(w1 < w0, w1 + 2*np.pi, w1); long = float(S.RAD1*(w1[8] - w0[8]))
    def arc(a, z): t = np.asarray(a)/long; g = np.interp(z, zs, w0)*(1 - t) + np.interp(z, zs, w1)*t; return np.stack([S.MID1[0] + S.RAD1*np.cos(g), S.MID1[1] + S.RAD1*np.sin(g), np.asarray(z, float)], -1)
    R = Side(arc, long, top, lambda P: np.concatenate([P[..., :2] - S.MID1, 0*P[..., :1]], -1)); z1 = L + T['storey']*np.ceil((H - L)/T['storey'])
    # the two sides wear light fins that stand out, the front and the round side are smooth
    vents = [(21.8, 27.5, L + .92, L + 2*4.2), (36.2, 40.5, L + .92, L + 4.2)]; gone = lambda a, z: np.any([(a > x0) & (a < x1) & (z > y0) & (z < y1) for x0, x1, y0, y1 in vents], 0)
    fin = lambda q: (.095, .27, FIN); A = skin_of(W, (.88, .90, .88), 31, 1.47, L, T['storey'], H, fin(0), .07, gone); skin_of(E, (.90, .93, .92), 41, 1.47, L, T['storey'], H, fin(0), .07); skin_of(F, (.78, .84, .86), 51, 1.42, L, T['storey'], H, None, .04)
    slots = [(long*f, long*f + 1.5, H - b, H - c) for f, b, c in ((.30, 11.2, 4.6), (.52, 11.2, 4.6), (.74, 11.2, 4.6))]; cut = lambda a, z: np.any([(a > x0) & (a < x1) & (z > y0) & (z < y1) for x0, x1, y0, y1 in slots], 0) | (a < 1.45); B = skin_of(R, (.94, .97, .96), 61, 1.46, L, T['storey'], H, None, .07, cut)
    for x0, x1, y0, y1 in vents:              # louvres of the plant floor above the garden
        x = A[(A > x0 - .8) & (A < x1 + .8)]; q = np.arange(y0 + .1, y1, .24); lt.ledges(W.face, x, q, .12, -.03, .20, tone=(.055, .055, .055)); lt.uprights(W.face, x, [y0], [y1], .08, .24, .20, tone=FIN); lt.ledges(W.face, np.concatenate([[x[0] - .06], x[1:-1], [x[-1] + .06]]), [y0, y1], .09, .29, .38, tone=DARKG, skip=lambda a, z: a < -9., ends=True)
    for x0, x1, y0, y1 in slots:               # three dark slots in the round side, high up
        i = np.searchsorted(B, x0); j = np.searchsorted(B, x1); lt.uprights(R.face, B[i - 1:j + 1], [y0], [y1], .06, .05, .38, tone=BLACK); lt.ledges(R.face, B[i - 1:j + 1], [y0, y1], .09, .052, .38, tone=BLACK); q = np.arange(y0, y1, .5); lt.ledges(R.face, B[i - 1:j + 1], q, .16, -.10, .24, tone=BLACK, skip=lambda a, z: ~cut(a, z))
    for i, s in enumerate((W, F, E, R)): backing(s, L - 4.); coping(s, .007*i, out=.30 if s in (W, E) else .09)
    # the set-back strip where the round side ends in the north-east: dark glass and closed plates by turns
    b0, b1, _ = rows(L, T['storey'], H - .4); lt.panels(R.face, np.array([.12, 1.42]), b0, np.minimum(b1, H - .4), 'Plate', (.115, .135, .155), back=.28); lt.uprights(R.face, np.array([1.46]), [L], [H - .02], .10, .06, .36, tone=STEEL)
    z = np.concatenate([[.2], np.arange(L - .4, H - .2, 2.1), [H - .2]]); c = lambda k: np.column_stack([corner(k, z), z]); into = lambda k, j: np.column_stack([corner(j, z) - corner(k, z), 0*z])
    edge(c(sw), into(sw, nw), into(sw, se), tone=LINEY); edge(c(se), into(se, sw), into(se, ne), tone=LINEY); tan = lambda k, s: np.column_stack([s*-(corner(k, z) - S.MID1)[:, 1], s*(corner(k, z) - S.MID1)[:, 0], 0*z]); edge(c(nw), into(nw, sw), tan(nw, -1), tone=(.42, .43, .43), size=.2); edge(c(ne), into(ne, se), tan(ne, 1), tone=(.30, .32, .34), size=.24)
    lt.uprights(F.face, np.array([1.42*1.]), [L - .12], [H - .02], .34, .02, .30, mat='Dark', tone=(.016, .018, .02)); lt.uprights(F.face, np.array([1.42 - .21, 1.42 + .21]), [L - .12], [H - .02], .05, .10, .20, tone=STEEL)          # the groove beside the west edge of the front
    foot1(W, F, E, R, L); crown1((W, F, E, R), H, T['roof'], corner, arc, long)


def foot1(W, F, E, R, L):
    """Below the garden on the shops: a tall hall of glass behind the shops, a band of metal, walls down into the ground."""
    for s, t in ((W, (.50, .56, .58)), (F, (.45, .55, .62)), (E, (.5, .57, .6)), (R, (.52, .60, .64))):
        o_ = .30 if s in (W, E) else .14; n = max(2, round(s.long/2.9)); A = np.linspace(0, s.long, n + 1); Z = np.array([.35, 4.0, 7.8, L - .65]); lt.panes(s.face, A, Z[:-1], Z[1:], kind='bare', tone=t, tilt=.0012, bow=.0022, even=.05); lt.uprights(s.face, A, Z[:-1], Z[1:], .10, .10, .12, tone=(.07, .075, .08)); lt.ledges(s.face, A, Z[1:-1], .09, .08, .12, tone=(.07, .075, .08))
        a = np.linspace(-.06, s.long + .06, 40) if s in (W, E) else np.linspace(0, s.long, 40); P = s.at(a, 0*a + L - .33); _, N, _ = s.face.frame(a, 0*a + L - .33); N = unit(N*[1, 1, 0]); lt.band(P, N, np.tile(UP, (40, 1)), [(-.4, -.33), (o_, -.33), (o_, .35), (-.4, .35)], 2.9, .01, 'Plate', STEEL, .03)
        a = np.linspace(0, s.long, 40); P = s.at(a, 0*a); _, N, _ = s.face.frame(a, 0*a); N = unit(N*[1, 1, 0]); lt.band(P, N, np.tile(UP, (40, 1)), [(-.5, S.FOOT), (.10, S.FOOT), (.10, .30), (.04, .36), (-.5, .36)], 1.6, .006, 'Stone', (.10, .10, .105), .05); lt.band(P, N, np.tile(UP, (40, 1)), [(-.46, S.FOOT + .05), (.07, S.FOOT + .05), (.07, .30), (-.46, .30)], None, 0., 'Dark', (.02,)*3, caps=False)
        Q = np.stack([s.at(a, 0*a + z) for z in np.linspace(.2, L - .4, 6)]); o = unit(s.away(Q)); lt.sheet(Q - o*.4, o)


def ring_of(sides, z, back, n=24):
    p = []
    for s in sides: a = np.linspace(0, s.long, n)[:-1]; q, N, _ = s.face.frame(a, 0*a + z); p.append(q[:, :2])
    p = np.concatenate(p); return p if S.area(p) > 0 else p[::-1]


def inward(p, d): return cw.inset(p, d)


def crown1(sides, H, roof, corner, arc, long):
    """The glass goes on above the roof as a parapet. Behind it a sunk walk, a light roof slab in the middle, a pit with machines in the south-east."""
    W, F, E, R = sides
    for s in sides: backing(s, roof - .2, .62, 5, 40, (.17, .18, .19), 'Plate', True, .02, .33)
    p = ring_of((W, F, E, R), roof, 0.); cw.top(inward(p, .45), roof, 'Roof', (.20, .195, .19)); c = p.mean(0)
    x = lambda f, g: np.array([(1 - f)*((1 - g)*A + g*B) + f*((1 - g)*D + g*C) for A, B, C, D in [[corner(k, roof) for k in (0, 3, 2, 1)]]][0]); quad = lambda f0, f1, g0, g1: [x(f0, g0), x(f1, g0), x(f1, g1), x(f0, g1)]
    body(quad(.02, .66, .10, .90), roof - .05, roof + 2.5, 'Plate', (.60, .53, .42), 'Roof', (.60, .55, .47)); body(quad(.10, .30, .30, .62), roof + 2.45, roof + 3.5, 'Plate', (.55, .54, .50), 'Roof', (.5, .5, .48)); r = np.random.default_rng(12)
    for f in np.arange(.70, .97, .085):          # cooling machines, fans on top
        for g in np.arange(.14, .84, .165): q = quad(f, f + .062, g, g + .125); h = roof + r.uniform(1.5, 2.3); body(q, roof - .05, h, 'Frame', np.array((.36, .37, .37))*r.uniform(.7, 1.15)); m = np.mean(q, 0); [tube([(*(m + (np.array(q[1]) - q[2])*k), h - .02), (*(m + (np.array(q[1]) - q[2])*k), h + .28)], .34*min(1.6, np.hypot(*(np.array(q[1]) - q[2]))*.7), 'Dark', (.05,)*3, 14) for k in (-.25, .25)]
    for f in (.70, .80, .90): a, b = x(f, .04), x(f, .96); cw.strip([(*a, roof + 3.4), (*b, roof + 3.4)], [UP]*2, [np.append(unit(np.array([b[1] - a[1], a[0] - b[0]])), 0)]*2, ((-.16, .16), (-.10, .10)), tone=(.42, .43, .44))          # steel over the pit


def hull1():
    S.use('PortBakuTower1'); z = np.array([S.FOOT, 45., S.T1['high']]); c = S.corners1(np.array([0., 45., 125.])); arc = S.ARC1; out = []
    for i, (a, b) in enumerate(((S.FOOT, 30.), (30., 70.), (70., 125.))): k = [q[(0, 1, 2)[i]] for q in c]; out.append((np.vstack([k[0], k[1], k[2], k[3], arc[-2:0:-1]]), a, b))
    return out


# --- tower 2 ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def ring2(n=400):
    """The curved line from the north-west corner past the front to the north-east corner."""
    return Way(S.RING2, smooth=True, step=.4)


def tower2():
    S.use('PortBakuTower2'); T = S.T2; L, H = T['line'], T['high']; w = ring2(); c = w.p.mean(0); flat2 = lambda a: np.stack([np.interp(a, w.s, w.p[:, k]) for k in (0, 1)], -1); long = w.long
    away = lambda P: np.concatenate([P[..., :2] - c - S.NORTH2*np.clip(((P[..., :2] - c)@S.NORTH2), -14, 14)[..., None]*.6, 0*P[..., :1]], -1); C = Side(lambda a, z: S.at2(flat2(a), z), long, lambda a, z: S.rim2(flat2(a)), away)
    a0, a1 = np.array(S.RING2[-1]), np.array(S.RING2[0]); ln = float(np.hypot(*(a1 - a0))); d = (a1 - a0)/ln; R = Side(lambda a, z: np.concatenate([a0 + np.asarray(a)[..., None]*d, np.broadcast_to(z, np.shape(a))[..., None]], -1), ln, lambda a, z: np.full(np.broadcast(a, z).shape, T['low'] - .02), lambda P: np.broadcast_to(np.append(-S.NORTH2, 0.), P.shape))
    A = skin_of(C, (.90, .97, .99), 71, 1.50, L, T['storey'], H, (.028, .03, (.16, .19, .22)), .05); B = skin_of(R, (.90, .97, .99), 81, 1.50, L, T['storey'], T['low'], (.028, .03, (.16, .19, .22)), .05)
    for s in (C, R): backing(s, L - 3., m=70); coping(s, .007 if s is R else 0., out=.13)
    z = np.concatenate([[.2], np.arange(L - .4, T['low'] - .5, 2.1), [T['low'] - .3]])
    for a in (0., long): P = S.at2(np.repeat(flat2(np.array([a])), len(z), 0), z); q = flat2(np.array([a + (1.5 if a == 0 else -1.5)]))[0]; edge(P, np.append(q - P[0, :2], 0.), np.append((d if a == long else -d), 0.), tone=(.30, .33, .36), size=.22)
    foot2(C, R, L, flat2, long, A); crown2(C, R, H, flat2, long)


def foot2(C, R, L, flat2, long, A):
    """The hall: two rows of tall clear panes on a dark plinth, round columns before it at the entrance."""
    for s in (C, R):
        n = round(s.long/3.); X = np.linspace(0, s.long, n + 1); Z = np.array([.40, 3.6, 6.4, L - .5]); lt.panes(s.face, X, Z[:-1], Z[1:], kind='bare', tone=(.50, .60, .66), tilt=.0012, bow=.0022, even=.05); lt.uprights(s.face, X, Z[:-1], Z[1:], .11, .12, .12, tone=(.07, .075, .08)); lt.ledges(s.face, X, Z[1:-1], .10, .09, .12, tone=(.07, .075, .08))
        a = np.linspace(0, s.long, 90); _, N, _ = s.face.frame(a, 0*a + 1.); N = unit(N*[1, 1, 0]); P = s.at(a, 0*a + L - .25); lt.band(P, N, np.tile(UP, (90, 1)), [(-.4, -.25), (.20, -.25), (.20, .22), (-.4, .22)], 3., .01, 'Plate', STEEL, .03)
        P = s.at(a, 0*a); lt.band(P, N, np.tile(UP, (90, 1)), [(-.5, S.FOOT), (.12, S.FOOT), (.12, .34), (.05, .41), (-.5, .41)], 1.6, .006, 'Stone', (.10, .10, .105), .05); lt.band(P, N, np.tile(UP, (90, 1)), [(-.46, S.FOOT + .05), (.09, S.FOOT + .05), (.09, .34), (-.46, .34)], None, 0., 'Dark', (.02,)*3, caps=False); Q = np.stack([s.at(a, 0*a + z) for z in np.linspace(.2, L - .3, 5)]); o = unit(s.away(Q)); lt.sheet(Q - o*.4, o)
    nose(C, flat2, long); hall2()


def nose(C, flat2, long):
    """Two light metal fins run from the ground to the top on both sides of the narrow front, and close the two bent sails off (photograph of 2023)."""
    w = ring2()
    for k, s_ in ((4, -1), (5, 1)):
        u = float(w.s[np.argmin(np.hypot(*(w.p - S.RING2[k]).T))]); q = flat2(np.array([u]))[0]; t = float(S.rim2(q[None])[0]); z = np.concatenate([[S.FOOT, 0.], np.arange(3., t - 1., 3.), [t + .25]]); P = S.at2(np.repeat(q[None], len(z), 0), z); _, N, _ = C.face.frame(np.full(len(z), u), np.clip(z, 0, t - .5)); N = unit(N*[1, 1, 0]); e = unit(np.cross(UP, N)); cw.strip(P, e, N, ((-.11, .11), (-.30, .46)), mat='Plate', tone=(.60, .61, .61))


def hall2():
    """The low glass hall west of the tower. Its light roof rises towards the tower like a wing; at the west end it bends round and comes down to the ground as a leaning edge. Behind the
    clear front one sees the lit hall. The edge stays 4 m clear of the middle of the service road in the west."""
    F = Way(S.HALL_FRONT, smooth=True, step=.5); L = F.long; top = lambda p: S.hall_top(p); ht = lambda u: top(F.at(np.asarray(u, float), 0.)[..., :2]); deep = lambda u: 1.5 + 2.7*(np.asarray(u, float)/L)**2
    # the edge: along the front from the tower to the west, round the corner, down to the ground; its section leans in under the roof
    u = np.concatenate([np.linspace(L, 3., 46), 2.3 + 0*np.arange(0)]); path = [(x, float(ht(x)), 0., 1.) for x in u]; r = 2.5; h0 = float(ht(2.6))
    for a in np.linspace(0, np.radians(100), 9)[1:]: path.append((3. - r*np.sin(a), h0 - r + r*np.cos(a), np.sin(a), np.cos(a)))
    x0, z0 = path[-1][:2]
    for f in np.linspace(0, 1, 7)[1:]: path.append((x0 + 1.9*f, z0*(1 - f) + S.FOOT*f, .98, -.17))
    R = []
    for x, z, nu, nz in path:                  # (nu, nz) points out of the frame, away from the hall
        k = 1. + .55*max(0., x/L); s_ = np.array([(.45, -float(deep(x)) - .5), (0., -1.2), (0., 0.), (.03, .10), (.15*k, .13), (.50*k, -.55), (.86*k, -1.35), (1.04*k, -float(deep(x)) - .45)]); du = x + s_[:, 0]*nu; dz = z - s_[:, 0]*nz; R.append(F.at(np.clip(du, .02, L), dz, s_[:, 1]))
    loft(np.array(R), 'Plate', (.58, .545, .48), size=3., closed=True, caps=True)
    # the roof and the plain sides
    ring = ring2(); g = ring.at(np.linspace(0, ring.long, 200), 0., -.5)[:, :2]; g = g[(g[:, 1] < 229.) & (g[:, 0] < 236.)]; g = g[np.argsort(g[:, 1])]; f = F.at(np.linspace(3.1, L - .6, 40), 0., -.8)[:, :2]; q = np.vstack([f, g, S.HALL_BACK]); q = q if S.area(q) > 0 else q[::-1]
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    T = [tuple(t) for t in tessellate_polygon([[Vector((*p, 0)) for p in q]])]
    for z, up, tone in ((-.10, 1, (.50, .48, .44)), (-.55, -1, (.4, .38, .35))): lay('Plate', np.column_stack([q, top(q) + z]), np.tile([-.087*up, 0, up*1.], (len(q), 1)), T, q/3., tone)
    for x in np.arange(187., 232., 3.2):       # standing seams of the roof
        y = np.linspace(180., 230., 400); ok = inside(cw.inset(q, .3), np.column_stack([x + 0*y, y])); y = y[ok]
        if len(y) > 20: cw.strip([(x, y[0], top([x, 0]) - .02), (x, y[-1], top([x, 0]) - .02)], [[1., 0, 0]]*2, [UP]*2, ((-.03, .03), (-.18, .04)), mat='Plate', tone=(.42, .41, .38))
    W = Way(np.array([S.HALL_BACK[1] + [.0, .0], [184.9, 191.9]])); B = Way(S.HALL_BACK)
    for w in (W, B):
        n = np.linspace(0, w.long, max(2, round(w.long/3.)) + 1)
        for a, b in zip(n[:-1], n[1:]):
            z1 = float(top(w.at((a + b)/2, 0.)[:2])) - .3; m = (a + b)/2
            if w is W and 4 < a < w.long - 5: glass(w, a + .2, b - .2, [.4, 3.2, z1 - 1.3], .25, 1.4, ['room', 'bare'], (.80, .82, .80), LINE, .06, .06, cell=lambda i, j, c: c*0 + HALL); boxes(w, a, b, S.FOOT, .4, -.7, 0., 'Stone', (.12, .12, .12)); boxes(w, a, b, z1 - 1.3, z1, -.7, 0., 'Plate', (.55, .53, .48)); boxes(w, [a, b - .2], [a + .2, b], .4, z1 - 1.3, -.7, -.01, 'Plate', (.55, .53, .48))
            else: boxes(w, a, b, S.FOOT, z1, -.7, 0., 'Plate', (.55, .53, .48), .02, gap=.006); skin(w, a, b, S.FOOT, z1 - .05, -.08)
        P = w.at(np.linspace(0, w.long, 12), 0.); P[:, 2] = top(P[:, :2]) - .02; d = np.append(w.at(1., 0., 1.)[:2] - w.at(1., 0., 0.)[:2], 0.); cw.strip(P, np.tile(d, (12, 1)), np.tile(UP, (12, 1)), ((-1.5, .55), (-.62, .06)), mat='Plate', tone=(.60, .57, .51))
    # the clear front, cut off under the slanting edge
    k = np.linspace(1.0, L, 60); G = Way(F.at(k, 0., -deep(k))[:, :2], smooth=True, step=.5); m = G.long; high = lambda a, z: np.broadcast_to(top(G.at(np.asarray(a, float), 0.)[..., :2]) - 1.02, np.broadcast(a, z).shape); H = Side(lambda a, z: G.at(a, z), m, high, lambda P: np.broadcast_to([.05, -1., 0.], P.shape), 0.)
    A = np.linspace(0, m, round(m/1.62) + 1); Z = np.array([.22, 3.15, 6.3, 9.45, 12.6])
    lt.panes(H.face, A, Z, np.append(Z[1:], 15.), tone=(1., .95, .84), tilt=.0010, bow=.0018, even=.04, cell=lambda i, j, c: c*0 + HALL); lt.uprights(H.face, A, Z, np.append(Z[1:], 15.), .06, .07, .22, tone=(.10, .105, .11)); lt.ledges(H.face, A, Z[1:], .06, .05, .12, tone=(.10, .105, .11)); backing(H, 0., .30, 6, 60, off=-.4)
    boxes(G, 0, m, S.FOOT, .22, -.8, .06, 'Stone', (.11, .11, .11))
    for x in (m*.52, m*.62, m*.72):           # round doors under the high part
        c = G.at(x, 0., .55); tube([(c[0], c[1], .05), (c[0], c[1], 2.75)], 1.25, 'Glass', (.60, .58, .54), 20); tube([(c[0], c[1], 2.72), (c[0], c[1], 3.1)], 1.34, 'Frame', (.08, .08, .085), 20); [tube([(c[0] + 1.27*np.cos(t), c[1] + 1.27*np.sin(t), .05), (c[0] + 1.27*np.cos(t), c[1] + 1.27*np.sin(t), 2.8)], .04, 'Frame', (.10, .10, .105), 6) for t in np.arange(8)*np.pi/4]
    e = np.linspace(1.5, L, 40); p = np.vstack([F.at(e, 0., 2.2)[:, :2], F.at(e[::-1], 0., -4.6)[:, :2]]); body(p, S.FOOT, .06, 'Pave', (.44, .42, .39), size=3.2)


def crown2(C, R, H, flat2, long):
    """Behind the slanting edge: the inside of the glass wall, a slanting deck of louvres a man's height below it, steel posts."""
    low = 2.6; a = np.linspace(0, long, 80); t = S.rim2(flat2(a)); P = np.stack([S.at2(flat2(a), t - .02 - x) for x in (0., 1.4, low, low + 1.2)]); o = C.away(P); o = unit(o); lt.sheet(P - o*.60, -o, 'Plate', (.17, .18, .20)); x = np.linspace(0, R.long, 24); Q = np.stack([R.at(x, 0*x + S.T2['low'] - .05 - y) for y in (0., 1.4, low, low + 1.2)]); o = R.away(Q); lt.sheet(Q - o*.60, -o, 'Plate', (.17, .18, .20))
    rim = np.concatenate([P[2][:, :2] - 0*a[:, None], Q[2][1:-1, :2]]); rim = rim if S.area(rim) > 0 else rim[::-1]; rim = cw.inset(rim, .25)
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    F = [tuple(f) for f in tessellate_polygon([[Vector((*q, 0)) for q in rim]])]; h = S.top2(rim) - low; g = np.array([*(-S.NORTH2*0), 1.]); lay('Roof', np.column_stack([rim, h]), np.tile(g, (len(rim), 1)), F, rim/2.4, (.13, .135, .14)); side = np.array([-S.NORTH2[1], S.NORTH2[0]])
    for d in np.arange(3., 41., 1.6):         # louvres from side to side
        c0 = S.RING2[0] + S.NORTH2*d; r = np.linspace(-6, 72, 400); q = c0 + np.outer(r, side); ok = inside(rim, q)
        if ok.sum() < 8: continue
        i = np.nonzero(ok)[0]; A_, B_ = q[i[2]], q[i[-3]]; z = float(S.top2(c0)) - low + .45; cw.strip([(*A_, z), (*B_, z)], [UP]*2, [np.append(S.NORTH2, 0)]*2, ((-.22, .22), (-.06, .06)), tone=(.30, .32, .34))


def inside(poly, q):
    p = np.asarray(poly, float); n = len(p); r = np.zeros(len(q), bool)
    for i in range(n): a, b = p[i], p[(i + 1) % n]; c = (a[1] > q[:, 1]) != (b[1] > q[:, 1]); r ^= c & (q[:, 0] < (b[0] - a[0])*(q[:, 1] - a[1])/(b[1] - a[1] if b[1] != a[1] else 1e-9) + a[0])
    return r


def hull2():
    w = ring2(); p = w.p[::max(1, len(w.p)//14)]; p = np.vstack([p, w.p[-1:]]); out = []
    for a, b, z in ((S.FOOT, 25., 5.), (25., 80., 50.), (80., 115., 90.), (115., 141., 120.)): q = S.at2(p, z)[:, :2]; out.append((q, a, b))
    q = S.at2(p, S.rim2(p))[:, :2]; out.append((q, 141., np.maximum(S.top2(q), 141.6)))
    for q in ([(184.4, 191.6), (206., 184.6), (212., 205.), (200.4, 229.), (186.6, 227.8)], [(206., 184.6), (229., 184.2), (225.5, 193.6), (212., 205.)]): q = np.array(q); out.append((q, S.FOOT, S.hall_top(q)))
    return out
