"""Builds the Baku Yacht Club: the pier from the quay, its round head and the arm behind it on steel piles, landing stages, the round house of dark glass with its open stair, two wings, the low hall, lamps, light arches, three plain boats."""
import numpy as np
from math import pi, cos, sin, hypot
import mason as m, bodies as b, ring, curtain as cw
from curtain import unit
import shape as S
b.SIZE.update(Concrete=6., Rust=6., White=4., Deck=6., Timber=2.4, Clad=3.)
CON, PAVE, RUST, WOOD = np.array([.46, .45, .42]), np.array([.40, .39, .37]), np.array([.165, .088, .062]), np.array([.30, .235, .165])
VIOLET, WHITE, INK, STEEL, ROOF = np.array([.170, .172, .270]), np.array([.72, .72, .70]), np.array([.018, .021, .026]), np.array([.10, .11, .12]), np.array([.13, .135, .15])
GLASS, BLUE, LINE = (.17, .29, .43), (.16, .25, .36), (.055, .075, .095)
r = lambda lo, hi, n=None: m.rng.uniform(lo, hi, n)
V = lambda *p: np.array(p, float)
xyz = lambda L, z: np.column_stack([np.atleast_2d(L), np.full(len(np.atleast_2d(L)), z)])
area = lambda q: .5*(q[:, 0]*np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1)*q[:, 1]).sum()


COUNT = [0, 0, 0]                                                          # neighbours differ by a few millimetres, so that no two faces share a plane
def nudge(i, n, d): COUNT[i] += 1; return (COUNT[i] % n)*d


def grow(L, d):
    """A closed outline moved out by d."""
    L = np.asarray(L, float); L = L if area(L) > 0 else L[::-1]; t = unit(np.roll(L, -1, 0) - L); n = np.stack([t[:, 1], -t[:, 0]], 1); a = np.roll(n, 1, 0); return L + (a + n)*d/np.maximum(1 + (a*n).sum(1), .35)[:, None]


def inside(p, L):
    x, y = p; L = np.asarray(L); a, c = L, np.roll(L, -1, 0); k = (a[:, 1] > y) != (c[:, 1] > y); return bool((k & (x < (c[:, 0] - a[:, 0])*(y - a[:, 1])/np.where(k, c[:, 1] - a[:, 1], 1.) + a[:, 0])).sum() % 2)


def cut(L, x0, x1, y0, y1):
    """The part of outline L that lies in a square field."""
    P = [tuple(p) for p in L]
    for k, v, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        Q = []
        for i, p in enumerate(P):
            q = P[(i + 1) % len(P)]; a, c = s*(p[k] - v), s*(q[k] - v)
            if a >= 0: Q.append(p)
            if a*c < 0: t = a/(a - c); Q.append(tuple(p[j] + (q[j] - p[j])*t for j in (0, 1)))
        P = Q
        if len(P) < 3: return None
    P = np.array(P); P = P[np.hypot(*(P - np.roll(P, 1, 0)).T) > .02]; return P if len(P) > 2 and abs(area(P)) > .08 else None


def field(L, step, turn=0.):
    """Slabs of the deck: an outline cut into square fields with open joints, each with its own grey."""
    c, s = cos(turn), sin(turn); R = np.array([[c, s], [-s, c]]); Q = np.asarray(L, float)@R.T; lo, hi = Q.min(0), Q.max(0)
    for x in np.arange(lo[0], hi[0], step):
        for y in np.arange(lo[1], hi[1], step):
            q = cut(Q, x + .012, min(x + step, hi[0] + 1) - .012, y + .012, min(y + step, hi[1] + 1) - .012)
            if q is not None: b.prism(q@R, -S.SLAB, r(-.004, .004), 'Concrete', CON*.8, top=('Deck', PAVE*r(.88, 1.12)*np.array([1, r(.985, 1.01), r(.96, 1.01)])), below=True)


def edge(L, high=.62, tone=CON*1.15, mat='Concrete', wide=.36):
    """The kerb along the rim of a deck; it stands 14 cm above it."""
    for i, (p, q) in enumerate(zip(L[:-1], L[1:])):
        p, q = V(*p), V(*q); l = hypot(*(q - p)); n = max(1, round(l/7.)); d = (q - p)/l
        for k in range(n): z = .14 + nudge(0, 7, .0026) + .0013*(mat == 'White'); b.bars([V(*(p + d*(l*k/n + (.006 if k else -.1))), z - high/2)], [V(*(p + d*(l*(k + 1)/n + (-.006 if k < n - 1 else .1))), z - high/2)], wide + .022 + .006*(i % 2), high, mat, tone*r(.9, 1.06))


def rail(L, z=0., high=1.02, rows=4, gap=(), closed=False, posts=2.05, tone=WHITE):
    """White steel rail along a line; gap: (from, to) in metres along it, left open."""
    L = [V(*p) for p in L]; L = L + [L[0]] if closed else L; u0 = 0.; k0 = 0
    for p, q in zip(L[:-1], L[1:]):
        l = hypot(*(q - p)); d = (q - p)/l; cuts = sorted([(max(a - u0, 0), min(c - u0, l)) for a, c in gap if a < u0 + l and c > u0]); s = 0.; runs = []
        for a, c in cuts: runs.append((s, a)); s = c
        runs.append((s, l)); u0 += l
        for a, c in runs:
            if c - a < .3: continue
            k0 += 1; j = .0017*(k0 % 4); n = max(1, round((c - a)/posts)); t = np.linspace(a + .04, c - .04, n + 1); P = xyz(p + d*t[:, None], z); e = lambda h: ([V(*(p + d*a), z + h + j)], [V(*(p + d*c), z + h + j)])
            b.bars(P - [0, 0, .06], P + [0, 0, high - .03], .055, .055, 'White', tone*.95); b.bars(*e(high), .07 + j, .05, 'White', tone)
            for h in np.linspace(.18, high - .20, rows): ring.tubes(*e(h), .016, 'White', tone*.95, n=5)


def strip(p, q, wide, top, step=7., rows=2, slab=.40):
    """Piles, cross beams and long beams under a narrow deck from p to q."""
    p, q = V(*p), V(*q); l = hypot(*(q - p)); d = (q - p)/l; o = V(-d[1], d[0]); n = max(1, round(l/step)); U = (np.arange(n) + .5)*l/n; X = np.linspace(-1, 1, rows)*(wide/2 - .55 if wide > 3 else wide/2 - .35); t = np.arctan2(d[1], d[0]); P = []
    for u in U:
        c = p + d*(u + r(-.1, .1)); b.turned([[*c, 0.]], t, -.22, .22, -wide/2 + .06, wide/2 - .06, top - slab - .46, top - slab + .02, 'Rust', RUST*r(.8, 1.2)); P += [[*(c + o*x), 0.] for x in X]
    top = top - nudge(2, 5, .003); P = np.array(P); k = len(P); ring.tubes(np.c_[P[:, :2], np.full(k, S.Z0)], np.c_[P[:, :2], np.full(k, top - slab - .40)], .36 if wide > 8 else .24, 'Rust', RUST*r(.75, 1.25, k)[:, None], n=12)
    for x in X: b.bars([[*(p + d*1.15 + o*(x + .02)), top - slab - .16]], [[*(q - d*.1 + o*(x + .02)), top - slab - .16]], .20, .30, 'Rust', RUST*r(.85, 1.1))


def fenders(L, out=.42, zs=(-2.35, -3.15)):
    """Two rows of old timber along the piles, for the boats to lean on."""
    for i, (p, q) in enumerate(zip(L[:-1], L[1:])):
        p, q = V(*p), V(*q); l = hypot(*(q - p)); d = (q - p)/l; o = V(d[1], -d[0])*out; n = max(1, round(l/3.6)); u = np.linspace(.3, l - .3, n + 1); c = p + o
        b.bars(xyz(c - o*.42 + d*u[:, None], -5.2 - .01*(i % 3)), xyz(c - o*.42 + d*u[:, None], -.42 - .006*(i % 4)), .20, .20, 'Timber', WOOD*r(.55, .95, n + 1)[:, None])
        for k, z in enumerate(zs): J = np.linspace(-.1, l + .1, max(1, round(l/5.4)) + 1); w = len(J) - 1; h = z + r(-.04, .04, w) + .003*(i % 4); b.bars(np.c_[c + d*(J[:-1, None] + .02), h], np.c_[c + d*(J[1:, None] - .02), h], .14, .26, 'Timber', WOOD*r(.7, 1.25, w)[:, None])


def decks():
    N, Q, H = S.PIER_N, S.PIER_S, S.HEAD; t = np.arctan2(N[1][1] - N[0][1], N[1][0] - N[0][0]); field([N[0], Q[0], Q[1], N[1]], 6.4, t); field(H, 6.4, t)
    M = [[(3.5, -35.6), (4.3, -64.0), (-10.6, -166.1), (-15.7, -163.3)], [(-10.6, -166.1), (-52.1, -216.7), (-54.8, -210.8), (-15.7, -163.3)], [(-52.1, -216.7), (-102.4, -209.6), (-101.8, -204.2), (-54.8, -210.8)]]
    for q in M: field(q, 5.8, np.arctan2(q[2][1] - q[1][1], q[2][0] - q[1][0]))
    mid = lambda a, c, k=.5: tuple(np.array(a) + (np.array(c) - np.array(a))*k)
    strip(mid(N[0], Q[0]), mid(N[1], Q[1]), 17.6, 0., rows=4, slab=S.SLAB); [strip(p, q, S.MOLE_W, 0., step=8., slab=S.SLAB) for p, q in S.MOLE]
    G = 7.2; X, Y = np.arange(-25., 60., G), np.arange(-66., 52., G); g = [(x, y) for x in X for y in Y if all(inside((x + dx, y + dy), H) for dx, dy in ((.7, 0), (-.7, 0), (0, .7), (0, -.7)))]
    P = np.array(g); k = len(P); ring.tubes(np.c_[P, np.full(k, S.Z0)], np.c_[P, np.full(k, -.80)], .36, 'Rust', RUST*r(.75, 1.25, k)[:, None], n=12); g = set(g)
    for i, (dx, dy) in enumerate(((G, 0), (0, G))): A = [p for p in g if any(abs(p[0] + dx - q[0]) + abs(p[1] + dy - q[1]) < .01 for q in g)]; A = np.array(sorted(A)); b.bars(np.c_[A, np.full(len(A), -.66 - .16*i)], np.c_[A + [dx, dy], np.full(len(A), -.66 - .16*i)], .30, .46, 'Rust', RUST*r(.8, 1.15, len(A))[:, None])
    # kerbs, taller where the head was given a new edge towards the boats
    edge(N, .62); edge(Q, .62); edge([H[17], *H[16:9:-1]][0:3], .62); edge(H[14:2:-1], .66); edge(H[15:13:-1], .62); edge(H[0:4], 1.35, WHITE*.80, 'White'); edge([(-15.7, -163.3), (3.5, -35.6)], .62); edge([(4.3, -64.), (-10.6, -166.1), (-52.1, -216.7), (-102.4, -209.6)], .62); edge([(-54.8, -210.8), (-15.7, -163.3)], .62); edge([(-101.8, -204.2), (-54.8, -210.8)], .62)
    fenders([N[1], N[0]]); fenders(Q); fenders([H[14], H[15], H[16], H[17]][::1][1:]); fenders([H[13], H[14], H[15]]); fenders(H[5:13]); fenders([(3.5, -35.6), (-15.7, -163.3)][::-1]); fenders([(-10.6, -166.1), (4.3, -64.)][::-1])


def stages():
    """Lower landing stages for the boats, with a gangway down from the pier."""
    Q0, Q1 = (V(*p) for p in S.PIER_S); e = unit(Q1 - Q0); gaps = []
    for i, (p, q, w) in enumerate(S.FINGERS):
        p, q = V(*p), V(*q); l = hypot(*(q - p)); d = (q - p)/l; o = V(-d[1], d[0]); t = np.arctan2(d[1], d[0]); z = S.LANDING - .012*(i % 2); n = max(1, round(l/2.2)); u = np.linspace(0, l, n + 1)
        for a, c in zip(u[:-1], u[1:]): b.turned([[*p, 0.]], t, a + .01, c - .01, -w/2, w/2, z - .20, z + r(-.006, .006), 'Timber' if w < 4.5 else 'Concrete', (WOOD*1.1 if w < 4.5 else CON*.95)*r(.85, 1.15))
        strip(p, q, w, z, step=6.5, slab=.20)
        for s in (-1, 1): b.bars([[*(p + o*s*(w/2 + .05)), z - .22 - .01*s]], [[*(q + o*s*(w/2 + .05)), z - .22 - .01*s]], .12, .30, 'Timber', WOOD*r(.6, .9)); k = np.arange(3., l - 1, 6.); c = p + o*s*(w/2 - .22) + d*k[:, None]; ring.tubes(xyz(c, z - .02), xyz(c, z + .30), .075, 'Rust', RUST*.8, n=8); ring.tubes(xyz(c - d*.16, z + .26), xyz(c + d*.16, z + .26), .05, 'Rust', RUST*.8, n=6)
        for a in np.arange(5., l - 2, 11.): c = p + d*a + o*(w/2 - .5); b.turned([[*c, z]], t, -.11, .11, -.10, .10, -.01, .86, 'White', WHITE*.9); b.turned([[*c, z]], t, -.115, .115, -.104, .104, .70, .80, 'Light', (.42, .42, .40))
        if i == 7: continue
        g = ((p - Q0)@e); gaps.append((g - .85, g + .85)); y0, y1 = 1.6, 5.8; f = lambda s, u, h: [*(p + d*u + o*s), h]          # gangway
        for s in (-.72, .72):
            b.bars([f(s, y0 - .2, .02)], [f(s, y1, z + .10)], .08, .22, 'White', WHITE*.8); ring.tubes([f(s, y0 - .1, 1.0)], [f(s, y1, z + 1.05)], .022, 'White', WHITE*.9, n=6); k = np.linspace(.03, .97, 4); A = np.array([f(s, y0 + (y1 - y0)*v, z*v) for v in k]); ring.tubes(A, A + [0, 0, 1.0], .02, 'White', WHITE*.9, n=5)
        k = (np.arange(13) + .5)/13; b.turned([[*p, 0.]], t, y0 + (y1 - y0)*k - .15, y0 + (y1 - y0)*k + .13, -.68, .68, z*k + .02, z*k + .06, 'Timber', WOOD*1.15*r(.85, 1.15, 13)[:, None])
        b.turned([[*p, 0.]], t, -1.2, y0 - .05, -.75, .75, -.13, .012, 'Timber', WOOD*1.1)
    return gaps


def glazed(L, rows, tone=GLASS, wide=1.5, kinds=None, cap=None, line=LINE):
    """Panes and thin bars along an open line, on heights `rows`."""
    L = np.asarray(L, float); t = L[-1] - L[0]; o = np.array([t[1], -t[0], 0.])/hypot(*t); w = cw.Wall(lambda z: xyz(L, z), np.linspace(rows[0], rows[-1], 3), o, spare=.5); a, e = w.ends(rows[0]); n = max(1, round((e - a)/wide)); q = (e - a)/n*1.0000001
    for i, (lo, hi) in enumerate(zip(rows[:-1], rows[1:])): cw.panes(w, q, lo, hi, tilt=.0035, tone=tone, kind=(kinds[i] if kinds else 'room'))
    cw.uprights(w, q, rows[0], rows[-1], face=.055, out=.04, tone=line); lift = nudge(1, 5, .0024)
    for z in rows[1:-1]: cw.ledges(w, q, z + lift, high=.05, out=.026, deep=.074, tone=line)


seg = lambda p, q, k=9: np.array(p, float) + (np.array(q, float) - np.array(p, float))*np.linspace(0, 1, k)[:, None]


def house():
    """The round house: glass on a dark core, cut flat to the west, and in the flat front a deep niche with the open stair."""
    top, fl = S.TOP - .78, S.FLAT; D = S.drum(80); lines = np.linspace(.12, top, 10); f = lambda s, n: S.at(s, n)
    for i in range(0, 80, 10): glazed(D[i:i + 11], lines, wide=1.48, kinds=['room' if k % 2 == 0 else 'strip' for k in range(9)])
    for s0, s1 in ((-S.CHORD, -5.3), (5.3, S.CHORD)): glazed(np.array([f(s, fl) for s in np.linspace(s0, s1, 5)]), lines, wide=.9, kinds=['room' if k % 2 == 0 else 'strip' for k in range(9)])
    I = S.drum(48, S.R - .32); core = np.vstack([[f(S.CHORD - .4, fl - .3)], I[1:-1], [f(-S.CHORD + .4, fl - .3), f(-4.75, fl - .3), f(-4.75, fl - 2.95), f(4.75, fl - 2.95), f(4.75, fl - .3)]]); b.prism(core, -.02, top + .05, 'Dark', INK)
    O = np.vstack([S.drum(80, S.R + .26)[1:-1], [f(-S.CHORD - .10, fl + .30), f(S.CHORD + .10, fl + .30)]]); b.prism(O, top, S.TOP, 'Clad', VIOLET, top=('Dark', ROOF), below=True); b.prism(grow(O, -.02), -.03, .13, 'Concrete', CON*.8)
    for x in (-1, 1): b.turned([[*f(x*S.CHORD, fl), 0.]], np.arctan2(*S.n_[::-1]), -.16, .13, -.14, .14, .1, top + .01, 'Clad', VIOLET*.95)
    # the niche: clad cheeks with open joints, lintel, glass at the back
    J = np.linspace(.1, top, 10)
    for x in (-1, 1):
        for lo, hi in zip(J[:-1], J[1:]): b.turned([[0., 0., 0.]], np.arctan2(*S.n_[::-1]), fl - 2.8, fl + .16, min(x*4.5, x*5.3), max(x*4.5, x*5.3), lo + .012, hi - .012, 'Clad', VIOLET*r(.93, 1.05))
        b.turned([[0., 0., 0.]], np.arctan2(*S.n_[::-1]), fl - 2.7, fl + .10, min(x*4.56, x*5.24), max(x*4.56, x*5.24), .05, top + .02, 'Dark', INK)
    bx = lambda s0, s1, n0, n1, z0, z1, mat, tone: b.turned([[0., 0., 0.]], np.arctan2(*S.n_[::-1]), n0, n1, s0, s1, z0, z1, mat, tone)
    bx(-4.52, 4.52, fl - .5, fl + .14, top - .55, top + .015, 'Clad', VIOLET*1.03); glazed(np.array([f(s, fl - 2.62) for s in np.linspace(-4.5, 4.5, 9)]), np.array([.12, 2.2, 4.45, 6.7, 8.95, 11.5, 13.4, top]), wide=1.5, tone=BLUE)
    A, Bz, C, Dz = S.FLOORS[1:]; k = 0
    for z, s0, s1 in ((C, -3.9, 2.6), (A, -3.9, 4.45)):                    # the two landings, faced with clad bands
        bx(s0, s1, fl - 2.45, fl + 1.6, z - .22, z, 'Concrete', CON); bx(s0 - .02, s1 + .02, fl + 1.58, fl + 1.68, z - .66, z + .06, 'Clad', VIOLET*1.08); [bx(*q, fl + .2, fl + 1.575, z - .655, z + .055, 'Clad', VIOLET*1.02) for q in ((s0 - .02, s0 + .06), (s1 - .06, s1 + .02))]
        rail([f(s0, fl + .2), f(s0, fl + 1.62), f(s1, fl + 1.62), f(s1, fl + .2)] if z == C else [f(s0, fl + .2), f(s0, fl + 1.62), f(-2.3, fl + 1.62)], z + .06, .98); z == A and rail([f(1.2, fl + 1.62), f(s1, fl + 1.62), f(s1, fl + .2)], z + .06, .98)
    for z, s in ((Dz, 1.4), (Bz, 1.15)):                                 # floors before the doors, balconies on both sides at the upper one
        bx(-4.45, 4.45, fl - 2.5, fl - 1.75, z - .24, z, 'Concrete', CON); bx(-4.46, 4.46, fl - 1.76, fl - 1.68, z - .5, z + .05, 'Clad', VIOLET*1.05)
        for x in (-1, 1): rail([f(x*4.4, fl - 1.72), f(x*(2.35 if x < 0 else 1.35), fl - 1.72)], z + .05, .98)
        for a, c, u, v in ((-s, -s + .13, 0., 2.6), (s - .13, s, 0., 2.6), (-.08, .08, .02, 2.55), (-s + .01, s - .01, 2.48, 2.62), (-s + .01, s - .01, .0, .12)): v = min(v, 2.6 if z == Dz else 2.1) + (.012 if u > 1 else 0.); u = min(u + (.01 if v < 1 else 0.), v - .10); bx(a, c, fl - 2.60 + .004*(k % 5), fl - 2.50 + .004*(k % 5), z + u, z + v, 'White', WHITE); k += 1
    def flight(s0, s1, n0, z0, n1, z1, tone=WOOD*.95):
        n = max(3, round((z0 - z1)/.18)); q = (np.arange(n - 1) + .5)/(n - 1); N, Zt = n0 + (n1 - n0)*q, z0 - (z0 - z1)*(np.arange(1, n))/n; h = abs(n1 - n0)/(n - 1); bx(s0 + .05, s1 - .05, N - h*.6, N + h*.6, Zt - .05, Zt, 'Timber', tone*r(.85, 1.1, n - 1)[:, None])
        for s in (s0, s1):
            P, Q = [*f(s, n0), z0 - .12], [*f(s, n1), z1 - .02]; b.bars([P], [Q], .07, .30, 'White', WHITE*.85); u = V(0, 0, 1.); ring.tubes([V(*P) + 1.1*u], [V(*Q) + 1.05*u], .022, 'White', WHITE, n=6); e = np.linspace(.04, .96, max(3, n//3))[:, None]; G = V(*P) + (V(*Q) - V(*P))*e; ring.tubes(G, G + 1.08*u, .018, 'White', WHITE*.95, n=5); [ring.tubes([V(*P) + w*u], [V(*Q) + w*u], .012, 'White', WHITE*.95, n=5) for w in (.42, .75)]
    flight(-2.25, 1.15, fl - 1.70, Dz, fl + .75, C); flight(-1.1, 1.1, fl - 1.70, Bz, fl + .35, A); flight(2.85, 3.75, fl - 1.68, C + .0, fl + 1.1, A); flight(-2.25, 1.15, fl + 1.66, A, fl + 6.0, .02)
    bx(2.62, 4.45, fl - 2.45, fl - 1.70, C - .2, C + .002, 'Concrete', CON)
    # roof: flat cone of grey sheet, rail, flood lamps on the rim, the mast and its stays
    q = np.arange(48)*2*pi/48; ring.loft(np.stack([np.c_[e*np.cos(q)*1., e*np.sin(q), np.full(48, z)] for e, z in ((10.9, S.TOP - .02), (10.8, S.TOP + .10), (.45, S.TOP + .95), (.40, S.TOP + 1.25), (.05, S.TOP + 1.30))]), 'Dark', ROOF*1.25, size=4.)
    E = grow(O, -.42)[::4]; rail(E, S.TOP, 1.05, rows=3, closed=True)
    for i in range(0, len(O), 3): p = O[i]; d = unit(p); t = np.arctan2(d[1], d[0]); b.turned([[*(p - d*.02), S.TOP]], t, -.20, .10, -.16, .16, .06, .26, 'Dark', INK*2); b.turned([[*(p - d*.02), S.TOP]], t, .098, .112, -.13, .13, .085, .235, 'Light', (.45, .45, .43)); b.turned([[*(p - d*.02), S.TOP]], t, -.10, -.02, -.03, .03, -.01, .07, 'Dark', INK*2)
    x, y, z = S.MAST; ring.pipe(np.array([[x, y, S.TOP + .3], [x, y, S.TOP + 5.], [x, y, z]]), .085, V(1, 0, 0), 'White', WHITE*.8, n=10); a = np.radians(np.r_[60., 180., 300., np.linspace(-62, -18, 9)]); e = np.where(np.arange(12) < 3, 11.2, 12.4); ring.tubes(np.tile([x, y, z - .6], (12, 1)), np.c_[e*np.cos(a), e*np.sin(a), np.full(12, S.TOP + .12)], .010, 'Dark', STEEL, n=3)


def wings():
    """The two wings and the ring that joins them behind the round house, two storeys; glass between bands of cladding."""
    U = np.array([*S.NORTH[:3], *S.RING, *S.SOUTH[1:]]); U = U if area(U) > 0 else U[::-1]; h = S.WING; n = len(U); b.prism(grow(U, -.34), -.02, h - .3, 'Dark', INK); b.prism(grow(U, .14), h - .66, h, 'Clad', VIOLET, top=('Dark', ROOF*1.5), below=True)
    away = [i for i in range(n) if min(hypot(*(U[i] - V(.2, -14.3))) + hypot(*(U[(i + 1) % n] - V(6.9, 12.5))), hypot(*(U[(i + 1) % n] - V(.2, -14.3))) + hypot(*(U[i] - V(6.9, 12.5)))) < .1]
    for i in range(n):
        p, q = U[i], U[(i + 1) % n]; l = hypot(*(q - p)); d = (q - p)/l; o = V(d[1], -d[0]); t = np.arctan2(d[1], d[0])
        if i in away: continue
        glazed(seg(p + d*.02, q - d*.02), [.34, 2.55], wide=1.55, tone=BLUE); glazed(seg(p + d*.02, q - d*.02), [3.88, h - .64], wide=1.55, tone=BLUE); j = .004*(i % 2)
        for z0, z1, w in ((-.02, .36, .10 + j), (2.53, 3.90, .12 + j)):
            k = max(1, round(l/3.1)); e = np.linspace(0, l, k + 1); b.turned([[*p, 0.]], t, e[:-1] + (.008 if l > 4 else .0), e[1:] - .008, -w, .27, z0 + .004*(i % 3), z1 + .004*(i % 3), 'Clad', VIOLET*r(.94, 1.05, k)[:, None])
        b.turned([[*p, 0.]], t, -.24, .24, -.16 - j, .30, -.01, h - .62, 'Clad', VIOLET*.96)
        if l > 14:                                                       # white doors to the deck
            for u in (l*.27, l*.71): [b.turned([[*p, 0.]], t, u + a, u + c, -.14 + .004*g, .05 - .004*g, z0, z1, 'White', WHITE) for g, (a, c, z0, z1) in enumerate(((-.92, -.82, .02, 2.5), (.82, .92, .02, 2.5), (-.05, .05, .03, 2.45), (-.83, .83, 2.36, 2.49), (-.83, .83, .025, .14)))]; b.turned([[*p, 0.]], t, u - .85, u + .85, -.112, -.02, .032, .40, 'Dark', INK*1.5)
    E = grow(U, -.30); k = (away[0] + 1) % n; L = [E[(k + i) % n] for i in range(n)]; rail(L, h, 1.0, rows=3)
    for p, q in zip(L[:-1], L[1:]):                                      # lamps on the rail, as in the night of 2010
        l = hypot(*(q - p)); c = p + (q - p)*((np.arange(max(1, int(l/4.1))) + .5)/max(1, int(l/4.1)))[:, None]; ring.tubes(xyz(c, h + 1.0), xyz(c, h + 1.10), .05, 'Dark', STEEL, n=8); ring.tubes(xyz(c, h + 1.10), xyz(c, h + 1.22), .075, 'Light', (.45, .45, .43), n=10)
    p, q = V(*S.NORTH[0]), V(*S.NORTH[1]); d = unit(q - p); b.turned([[*(p + d*1.25), 0.]], np.arctan2(d[1], d[0]), -.33, .33, -.35, 1.1, -.03, 8.9, 'Clad', VIOLET*1.25)


def hall():
    """The low hall at the south end: not yet there in 2010, open to the boats in 2014."""
    H = np.array(S.HALL); H = H if area(H) > 0 else H[::-1]; h = S.HALL_TOP; b.prism(grow(H, -.36), -.02, h - .4, 'Dark', INK); b.prism(grow(H, .16), h - .84, h, 'Clad', VIOLET*1.05, top=('Dark', ROOF*1.9), below=True)
    for i in range(len(H)):
        p, q = H[i], H[(i + 1) % len(H)]; l = hypot(*(q - p)); d = (q - p)/l; t = np.arctan2(d[1], d[0]); j = .004*(i % 2)
        glazed(seg(p + d*.02, q - d*.02), [.42, 2.35, h - .82], wide=1.45, tone=BLUE, kinds=['room', 'strip'])
        k = max(1, round(l/3.1)); e = np.linspace(0, l, k + 1); b.turned([[*p, 0.]], t, e[:-1] + .008, e[1:] - .008, -.11 - j, .27, -.02 + .004*(i % 3), .44 + .004*(i % 3), 'Clad', VIOLET*r(.92, 1.03, k)[:, None]); b.turned([[*p, 0.]], t, -.26, .26, -.17 - j, .30, -.01, h - .80, 'Clad', VIOLET)
    x, y = 8.6, -58.; ring.tubes([[x, y, h - .05]], [[x, y, h + 2.55]], .24, 'Dark', STEEL*.8, n=14); ring.tubes([[x, y, h + 2.68]], [[x, y, h + 2.74]], .36, 'Dark', STEEL*.8, n=14); [ring.tubes([[x + a, y + c, h + 2.5]], [[x + a, y + c, h + 2.7]], .015, 'Dark', STEEL, n=4) for a, c in ((.2, 0), (-.2, 0), (0, .2), (0, -.2))]
    ring.pipe(np.array([[12., -50., h - .05], [12., -50., h + .75], [12., -50.3, h + 1.02], [12., -50.8, h + 1.1], [12., -53.2, h + 1.05], [12., -53.6, h + .9], [12., -53.75, h + .5]]), .30, V(1, 0, 0), 'Dark', STEEL*.9, n=12); ring.tubes([[14.5, -47.5, h - .02]], [[14.5, -47.5, h + 1.15]], .13, 'Dark', STEEL, n=10)


def lamp(p, t, high=8.4):
    p = V(*p); ring.pipe(np.array([[*p, -.05], [*p, 1.1], [*p, high]]), .075, V(1, 0, 0), 'White', WHITE*.85, n=8); ring.tubes([[*p, -.02]], [[*p, 1.0]], .12, 'White', WHITE*.8, n=10)
    for a in (t, t + 2*pi/3, t + 4*pi/3):
        d = V(cos(a), sin(a)); q = p + d*1.35; ring.tubes([[*p, high - .05]], [[*q, high + .62]], .032, 'White', WHITE*.85, n=6); b.turned([[*q, high + .60]], a, -.18, .42, -.13, .13, -.02, .12, 'White', WHITE*.8); b.turned([[*q, high + .60]], a, -.10, .36, -.10, .10, -.034, -.018, 'Light', (.45, .45, .42))


def arch(x, high, span):
    """A light arch of white lattice over the pier, with small floods under it."""
    N0, N1, Q0, Q1 = (V(*p) for p in (*S.PIER_N, *S.PIER_S)); a = N0 + (N1 - N0)*(x - N0[0])/(N1[0] - N0[0]); e = Q0 + (Q1 - Q0)*(x - Q0[0])/(Q1[0] - Q0[0]); c = (a + e)/2; o = unit(a - e); d = V(o[1], -o[0]); leg = 3.1; w = .22; k = 26
    F = lambda u, z, s: V(*(c + o*u + d*s), z); th = np.linspace(0, pi, k + 1); T = lambda th, s, e_: F((span/2 + e_)*cos(th), leg + (high - leg + e_)*sin(th), s)
    for s in (-w, w):
        for e_ in (0., .5): ring.pipe(np.array([T(v, s, e_) for v in th]), .032, V(*d, 0), 'White', WHITE*.9, n=6)
        G = [T(v, s, (i % 2)*.5) for i, v in enumerate(np.linspace(0, pi, 2*k + 1))]; ring.tubes(G[:-1], G[1:], .017, 'White', WHITE*.9, n=5)
    for e_ in (0., .5): ring.tubes([T(v, -w, e_) for v in th], [T(v, w, e_) for v in th], .017, 'White', WHITE*.9, n=5)
    for u in (-1, 1):
        q = [(u*(span/2 + e_), s) for e_, s in ((0., -w), (.5, -w), (.5, w), (0., w))]; ring.tubes([F(a_, -.02, s) for a_, s in q], [F(a_, leg + .05, s) for a_, s in q], .036, 'White', WHITE*.9, n=6); z = np.linspace(.15, leg, 7)
        for (a0, s0), (a1, s1) in zip(q, q[1:] + q[:1]): ring.tubes([F(a0, v, s0) for v in z[:-1]], [F(a1, v, s1) for v in z[1:]], .017, 'White', WHITE*.9, n=5); ring.tubes([F(a0, v, s0) for v in z], [F(a1, v, s1) for v in z], .015, 'White', WHITE*.9, n=5)
        b.turned([[*F(u*(span/2 + .25), 0., 0.)[:2], 0.]], np.arctan2(o[1], o[0]), -.45, .45, -.42, .42, -.01, .04, 'White', WHITE*.7)
    for v in np.linspace(.45, pi - .45, 8): p = T(v, 0., -.30); b.turned([p], np.arctan2(o[1], o[0]), -.17, .17, -.15, .15, -.16, .16, 'Dark', STEEL); b.turned([p], np.arctan2(o[1], o[0]), -.14, .14, -.12, .12, -.172, -.158, 'Light', (.45, .45, .42)); ring.tubes([p + [0, 0, .15]], [p + [0, 0, .42]], .015, 'Dark', STEEL, n=4)


def buoy(p, d, z=.62):
    """An orange life ring on the rail."""
    p, d = V(*p), V(*d); q = np.arange(14)*2*pi/14; c = V(*p, z); u = V(*d, 0); w = V(0, 0, 1.); P = c + .28*(np.cos(q)[:, None]*u + np.sin(q)[:, None]*w); o = np.cross(u, w); t = np.arange(7)*2*pi/7
    ring.loft(np.stack([P[i] + .062*(np.cos(t)[:, None]*unit(P[i] - c) + np.sin(t)[:, None]*o) for i in range(14)]), 'White', np.array([.62, .115, .035]), round_=True, size=4.)


def furniture(gaps):
    N, Q, H = S.PIER_N, S.PIER_S, S.HEAD; k = .22; e = lambda L, d: [tuple(p) for p in np.array(L)]
    rail([H[17], *H[16:5:-1]] if False else [N[0], N[1], H[16], H[15], H[14], H[13], H[12], H[11], H[10], H[9], H[8], H[7], H[6], H[5]], .14, .92); rail(Q, .14, .92, gap=gaps); rail([H[0], H[1], H[2], (4.1, -56.)], .14, .92)
    n0, n1, q0, q1 = V(*N[0]), V(*N[1]), V(*Q[0]), V(*Q[1])
    for u in np.arange(.07, .95, .145): p = n0 + (n1 - n0)*u; lamp(p + V(-.05, -1.1), -.15)
    for p in ((44.5, 12.), (40., -38.), (24., 44.)): lamp(p, .5)
    arch(-66., 7.5, 15.0); arch(-128., 7.9, 15.4)
    d = unit(n1 - n0); [buoy(n0 + (n1 - n0)*u + V(d[1], -d[0])*.10, d) for u in np.linspace(.06, .96, 9)]; d = unit(q1 - q0); [buoy(q0 + (q1 - q0)*u + V(-d[1], d[0])*.10, d) for u in (.10, .24, .40, .55, .70, .90)]
    for p, q, w in [(n0, n1, 14), (V(-10.6, -166.1), V(4.3, -64.), 7), (V(-101.8, -204.2), V(-54.8, -210.8), 3), (V(-15.7, -163.3), V(3.5, -35.6), 8)]:          # bollards
        d = unit(q - p); o = V(d[1], -d[0])*(.62 if w != 14 else .75); c = p + o*(1 if w in (14,) else -1 if w in (7, 8, 3) else 1) + (q - p)*((np.arange(w) + .5)/w)[:, None]; ring.tubes(xyz(c, -.02), xyz(c, .34), .13, 'Rust', RUST*.7, n=10); ring.tubes(xyz(c, .30), xyz(c, .42), .20, 'Rust', RUST*.7, n=10)
    p, d = V(-.6, -84.), unit(V(-15.7, -163.3) - V(3.5, -35.6)); t = np.arctan2(d[1], d[0]); [b.turned([[*p, 0.]], t, -.9, .9, a, c, z0, z1, 'Timber', WOOD*r(.9, 1.1)) for a, c, z0, z1 in ((-.24, -.12, .42, .46), (-.09, .03, .42, .46), (.06, .18, .42, .46), (.22, .26, .55, .66), (.22, .26, .72, .83))]; [b.turned([[*p, 0.]], t, a - .03, a + .03, -.22, .22, -.01, .42, 'Dark', STEEL) for a in (-.7, .7)]; [b.turned([[*p, 0.]], t, a - .03, a + .03, .17, .215, .40, .86, 'Dark', STEEL) for a in (-.7, .7)]


def boat(at, turn, long, beam, free, draft, tone=WHITE, cabin=None, mast=0., cover=None):
    """A plain white boat, no make in mind: a lofted hull, a deck, a cabin with dark windows; mast: a sailing boat."""
    c, s = cos(turn), sin(turn); W = lambda x, y, z: np.stack([at[0] + np.asarray(x)*c - np.asarray(y)*s, at[1] + np.asarray(x)*s + np.asarray(y)*c, S.WATER + np.asarray(z) + 0*np.asarray(x)], -1); u = np.linspace(-.5, .5, 17)
    half = lambda v: beam/2*np.clip(1 - np.clip((v + .12)/.62, 0, 1)**2.3, 0, 1)*(1 - .16*np.clip((-.12 - v)/.38, 0, 1)**1.5) + .02; sheer = lambda v: free*(1 + .32*np.clip(v + .1, 0, 1)**1.6); keel = lambda v: -draft*(1 - np.clip((v - .12)/.38, 0, 1)**2.2) + .02
    y = np.array([1., .97, .86, .55, .12, -.12, -.55, -.86, -.97, -1.]); f = np.array([0., .30, .62, .86, 1., 1., .86, .62, .30, 0.]); S_ = []
    for v in u: w = half(v); S_.append(W(np.full(10, v*long + .10*long*max(v, 0)*0) + np.clip(v - .3, 0, 1)*long*.35*(1 - f), y*w, sheer(v) + (keel(v) - sheer(v))*f))
    ring.loft(np.array(S_), 'White', tone, size=4.); L = np.array([(v*long + np.clip(v - .3, 0, 1)*long*.35, half(v)) for v in u]); P = np.vstack([L, L[::-1]*[1, -1]])
    for z0, z1, k, mat, tn in ((-.02, .05, 1.012, 'White', tone*.92), (.030, .078, .93, 'Timber', WOOD*1.5)):          # rubbing strake and deck, following the sheer
        q = np.vstack([np.c_[L[:, 0]*(k if k < 1 else 1.006), L[:, 1]*k], np.c_[L[::-1, 0]*(k if k < 1 else 1.006), -L[::-1, 1]*k]]); h = np.r_[sheer(u), sheer(u[::-1])]; g = W(q[:, 0], q[:, 1], h); b.prism(g[:, :2], g[:, 2] + z0, g[:, 2] + z1, mat, tn, below=True)
    for a, e_, w, z0, z1, rake in cabin or ():                                 # rooms on deck: a white body, a band of dark glass, a roof
        w0 = free + .06; box = lambda o, za, zb, k: np.stack([W(np.array([a*long - o + (rake*.35)*(zz - z0), e_*long + o - rake*(zz - z0), e_*long + o - rake*(zz - z0), a*long - o + (rake*.35)*(zz - z0)]), np.array([-1, -1, 1, 1])*(w*beam/2*(1 - .10*(zz - z0)) + o), w0 + zz) for zz in (za, zb)])
        h = z1 - z0; ring.loft(box(0., z0 - .12, z0 + h*.40, 0), 'White', tone, size=4.); ring.loft(box(-.03, z0 + h*.38, z0 + h*.90, 0), 'Glass', (.35, .40, .44), size=4.); ring.loft(box(.05, z0 + h*.88, z1, 0), 'White', tone, size=4.)
    e = L[(u > -.46)]; q = np.vstack([np.c_[e[:, 0], e[:, 1]*.93], np.c_[e[::-1, 0], -e[::-1, 1]*.93]]); v = np.r_[u[u > -.46], u[u > -.46][::-1]]; G = W(q[:, 0], q[:, 1], sheer(v) + .04); k = np.arange(len(G)); T = G + [0, 0, .55]; ring.tubes(G[::2], T[::2], .013, 'White', WHITE*.8, n=5); ring.tubes(T[:-1], T[1:], .013, 'White', WHITE*.8, n=5)
    if mast:
        z = free + .05; ring.pipe(np.array([W(.06*long, 0., z), W(.06*long, 0., z + mast*.5), W(.06*long, 0., z + mast)]), .065, V(1, 0, 0), 'White', WHITE*.85, n=8); ring.tubes([W(.05*long, 0., z + 1.35)], [W(-.33*long, 0., z + 1.25)], .05, 'White', WHITE*.85, n=8); ring.tubes([W(.04*long, 0., z + 1.52)], [W(-.32*long, 0., z + 1.40)], .13, 'White', np.array(cover), n=9, r2=.08)
        for q in ((.54*long, 0.), (-.48*long, 0.), (.05*long, beam*.47), (.05*long, -beam*.47)): ring.tubes([W(.06*long, 0., z + mast - .1)], [W(*q, z + .05)], .008, 'Dark', STEEL, n=3)
        k = z + mast*.55; ring.tubes([W(.06*long, -beam*.33, k)], [W(.06*long, beam*.33, k)], .025, 'White', WHITE*.85, n=6)


def boats():
    boat((-92.0, -13.5), np.radians(262), 10.8, 3.2, 1.05, 1.0, cabin=((-.12, .18, .62, 0., .55, .9),), mast=13.2, cover=(.40, .035, .025)); boat((-126.6, -14.), np.radians(82), 12.4, 3.9, 1.35, .8, cabin=((-.28, .16, .78, 0., 1.35, .55), (-.22, .02, .62, 1.33, 2.35, .5))); boat((-165.6, -4.5), np.radians(80), 7.4, 2.5, .85, .45, cabin=((-.05, .14, .74, 0., .95, .8),))


def build(): decks(); g = stages(); house(); wings(); hall(); furniture(g); boats()


def hull():
    """Plain closed bodies for cars; under the decks it is closed, no boat fits through."""
    from mathutils.geometry import tessellate_polygon
    N, Q, H = S.PIER_N, S.PIER_S, np.array(S.HEAD); z = S.Z0; out = [([N[0], Q[0], Q[1], N[1]], z, 0.)]
    out += [([(3.5, -35.6), (4.3, -64.), (-10.6, -166.1), (-15.7, -163.3)], z, 0.), ([(-10.6, -166.1), (-52.1, -216.7), (-54.8, -210.8), (-15.7, -163.3)], z, 0.), ([(-52.1, -216.7), (-102.4, -209.6), (-101.8, -204.2), (-54.8, -210.8)], z, 0.)]
    out += [(H[list(k)], z, 0.) for k in ((0, 1, 16, 17), (1, 2, 15, 16), (2, 3, 5, 14, 15)[:4] + (15,), (5, 6, 8, 14), (6, 7, 8), (8, 9, 10, 11, 12, 13, 14))]
    for p, q, w in S.FINGERS: p, q = V(*p), V(*q); d = unit(q - p); o = V(-d[1], d[0])*w/2; out.append(([p + o, p - o, q - o, q + o], z, S.LANDING))
    D = S.drum(20); out += [(np.vstack([D, []]) if False else D, -.1, S.TOP), (S.NORTH, -.1, S.WING), (S.SOUTH, -.1, S.WING)]; R = np.array(S.RING); out += [(np.array([R[i], R[i + 1], R[i + 1]*.42, R[i]*.42]), -.1, S.WING) for i in range(len(R) - 1)]
    h = np.array(S.HALL); out += [(h[[0, 1, 5, 8]], -.1, S.HALL_TOP), (h[[1, 2, 3, 4, 5]], -.1, S.HALL_TOP), (h[[5, 6, 7, 8]], -.1, S.HALL_TOP)]
    f = S.at; out += [([f(-3.9, S.FLAT - .1), f(-3.9, S.FLAT + 1.65), f(2.6, S.FLAT + 1.65), f(2.6, S.FLAT - .1)], 8.3, 9.05), ([f(-3.9, S.FLAT - .1), f(-3.9, S.FLAT + 1.65), f(4.45, S.FLAT + 1.65), f(4.45, S.FLAT - .1)], 3.85, 4.55)] + [([f(-2.25, S.FLAT + 1.6), f(-2.25, S.FLAT + 1.66 + 4.34*k), f(1.15, S.FLAT + 1.66 + 4.34*k), f(1.15, S.FLAT + 1.6)], -.1, 4.5*(1 - k) + .5) for k in (.4, .7, 1.)]
    return out
