"""Sharg Bazaar (Şərq Bazarı) on Khatai avenue: sixteen domes of small metal pyramids over a stone lower storey with terraces, the great gate with its two stone slabs and the
carved board, the flights of steps, five towers. x runs along the avenue to the north-east, y to the back, z up; z = 0 is the pavement before the gate. The avenue lies at y < -53.
Every size stands in the first lines; README.md says where each comes from."""
import numpy as np
import mason as m, bodies as bd, curtain as cw, ring
from curtain import lay, unit

dice = np.random.default_rng(1983)
DEEP = -3.2
FLOOR, BELT, WALL = 4.0, 3.6, 5.0                        # the terraces; the shadow line in the wall; the top of the wall round them
# domes: x, y, corners, half width across the flats, foot of the dome, top, kind, turned by (degrees)
BIG, SMALL = 13.86, 5.6
DOMES = dict(Q=(-18.3, -4.4, 8, BIG, 12.0, 23.1), R=(5., 18., 8, BIG, 10.0, 20.3), P=(15.6, -22.8, 8, BIG, 8.0, 18.9), E=(39.2, -39., 8, 10.3, 6.2, 14.1),
             S1=(-32.2, -35.2, 4, SMALL, 8., 13.4), S2=(-21., -35.215, 4, SMALL, 8., 13.4), S3=(-18.5, -23.3, 4, SMALL, 8., 13.4), S4=(-7.3, -23.5, 4, SMALL, 8., 13.4), S5=(-33.6, -18.6, 4, SMALL, 8., 13.4, 45.),
             S6=(-38.3, -4.8, 4, SMALL, 8., 13.4), S7=(-32.3, 9.6, 4, SMALL, 8., 13.4, 45.), S8=(-18.6, 15.3, 4, SMALL, 8., 13.4), S9=(29.3, 10.9, 4, SMALL, 8., 13.4), S10=(29.1, -1., 4, SMALL, 8., 13.4), S11=(16.4, -1.3, 4, SMALL, 8., 13.4),
             S12=(40., -24.5, 4, 5.2, 5.4, 10.7))
for _i, _k in enumerate(DOMES): DOMES[_k] = (*DOMES[_k][:4], DOMES[_k][4] + .009*(_i % 5), *DOMES[_k][5:])          # rims that touch must not lie in one plane
SILL = dict(Q=8.1, R=6.1)                                # where their windows begin; the others stand on the terrace
# the lower storey, against the clock from the corner at the parking place
BASE = [(-40.3, -45.5), (-13.1, -45.5), (-13.1, -44.4), (-8.2, -44.4), (-8.2, -36.8), (2.9, -36.8), (2.9, -39.2), (7.0, -41.5), (31.5, -41.5), (31.5, -33.), (34.6, -29.9), (34.6, -19.), (36.3, -19.), (36.3, 20.), (25., 20.), (25., 33.5), (-29.9, 33.5), (-51., 8.), (-50., -18.), (-41.5, -26.8)]
CORE = [(-32., -34.), (-21., -34.), (-14.2, -27.9), (-4., -27.9), (-1.6, -27.6), (2.2, -27.6), (16., -21.), (29., -5.), (29., 11.), (12., 14.), (5., 20.), (-17., 16.), (-31., 10.), (-37., -4.), (-33., -18.)]          # flat roof between the domes
TOWERS = [(-43.9, -24.9, -45., 3.1, 2.8, 15.7), (-33.2, 21.8, 0., 3.1, 2.8, 16.2), (-4.4, -12.6, -45., 3.0, 2.8, 18.4), (32.2, -8.75, -90., 2.9, 2.8, 14.4)]     # x, y, turned by, wide, deep, top
LAMPS = [(-43., -49.2), (-3.6, -51.4), (51.6, -53.4)]
YARD = [(25., 33.5), (25., 52.5), (-14.4, 52.5), (-29.9, 33.5)]

STONE, STUD, RIB, FASCIA = np.array([.86, .725, .555]), np.array([.84, .88, .91]), np.array([.42, .375, .32]), np.array([.46, .415, .36])
STEEL, DARK, GLASS, ROOF, PAVE = np.array([.030, .031, .033]), np.array([.018, .018, .02]), (.34, .38, .40), np.array([.17, .165, .16]), np.array([.71, .61, .485])
GREEN, WOOD, LINE = np.array([.030, .062, .018]), np.array([.20, .10, .042]), np.array([.055, .040, .032])


# --- domes ----------------------------------------------------------------------------------------------------------------------------------------------
def shape(half, z0, z1, n):
    """The line of a dome from its foot to near its top: distance of the flats from the middle, height, and the way along it."""
    t = np.linspace(0, np.pi/2, n + 1); a, h = np.cos(t), .93*np.sin(t) + .07*(1 - np.cos(t)); a, z = half*a, z0 + (z1 - z0)*h; s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(a), np.diff(z)))]); return a, z, s


def dome(name):
    x, y, k, half, z0, z1, *t = DOMES[name]; turn = np.radians(t[0] if t else 0.); big = k == 8; o = np.array([x, y, 0.]); n = 26 if big else 18; a, z, s = shape(half, z0, z1, n); q = np.tan(np.pi/k)
    wide = np.interp(np.arange(n + 1)/n, [0, .55, 1], [1.95, 1.38, .62] if big else [1.34, .98, .46]); bar = np.interp(np.arange(n + 1)/n, [0, 1], [.44, .32] if big else [.32, .23]); cut = wide/2/np.cos(np.pi/k)       # rib pair, from edge to edge; one rib
    last = n - (2 if big else 2); half_face = a*q - cut; last = int(np.nonzero(half_face > .02)[0].max()); dz, da = np.gradient(z), np.gradient(a); nh, nv = dz/np.hypot(da, dz), -da/np.hypot(da, dz)
    corners = []
    for i in range(k):                                      # the fields of metal between the ribs
        f = turn + 2*np.pi*i/k; e, g = np.array([np.cos(f), np.sin(f), 0]), np.array([-np.sin(f), np.cos(f), 0])
        l = np.arange(last + 1); u = np.array([-1, -.5, 0, .5, 1]); W = half_face[l, None]*u; P = o + a[l, None, None]*e + W[..., None]*g + z[l, None, None]*np.array([0, 0, 1]); N = np.broadcast_to((nh[l, None]*e + nv[l, None]*np.array([0, 0, 1]))[:, None], P.shape)
        c = dice.integers(0, 4, 2)*.5; UV = np.stack([W/2.2 + c[0], np.broadcast_to(s[l, None]/2.2 + c[1], W.shape)], -1); lay('HeroStud', P.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(5, last + 1), UV.reshape(-1, 2), STUD*dice.normal(1, .012)); corners.append((P[:, 0], P[:, -1]))
    for i in range(k):                                      # the strips under the ribs, the cover at the top, the floor: the shell is closed
        A, B = corners[i][1], corners[(i + 1) % k][0]; mid = unit(((A[0] + B[0])/2 - o)*[1, 1, 0]); Q = np.stack([A[:-1], B[:-1], B[1:], A[1:]], 1); bd.quads(Q, nh[:last, None]*mid + nv[:last, None]*np.array([0, 0, 1.]), 'HeroStud', STUD*.5)
    top = np.concatenate([[corners[i][0][last], corners[i][1][last]] for i in range(k)]); foot = np.concatenate([[corners[i][0][0], corners[i][1][0]] for i in range(k)])
    for loop, w in ((top, 1.), (foot, -1.)): lay('HeroStud', loop, np.tile([0, 0, w], (2*k, 1)), [[0, j, j + 1] for j in range(1, 2*k - 1)], loop[:, :2]/2.2, STUD*.5)
    deep = np.tan(np.pi/k)
    for i in range(k):                                      # two ribs at each corner, between them a slit: glass below, a smooth plate above
        A, B = corners[i][1], corners[(i + 1) % k][0]; M = (A + B)/2; e = unit((M[0] - o)*[1, 1, 0]); g = np.array([-e[1], e[0], 0.]); l = np.arange(last + 1); M = np.vstack([M, M[-1] + (M[-1] - M[-2])*.35]); w2 = np.append(wide[l], wide[last]*.9)/2 + .04; b2 = np.append(bar[l], bar[last]); dm = np.gradient(M, axis=0); nn = unit(np.cross(g, dm)); nn = np.where((nn@e)[:, None] < 0, -nn, nn); up = .20 if big else .15
        M[0] = M[0] + unit(M[0] - M[1])*.05
        for d in (-1, 1):
            outer, inner = M + g*(d*w2)[:, None], M + g*(d*(w2 - b2))[:, None]; h1, h0 = up + .02*d*(i % 2), -.42
            S = np.stack([outer + nn*h0, inner + nn*h0, inner + nn*h1, outer + nn*h1], 1); tube(S, 'HeroConcrete', RIB*dice.normal(1, .025))
        inn = np.maximum(w2 - b2, .05) + .03; cutat = int(round(last*(.52 if big else .54)))
        for (l0, l1), mat, tone, h in (((0, cutat), 'HeroGlass', None, .03), ((cutat, last), 'HeroConcrete', RIB*1.02, .09)):
            j = np.arange(l0, l1 + 1); S = np.stack([M[j] - g*inn[j, None] - nn[j]*.3, M[j] + g*inn[j, None] - nn[j]*.3, M[j] + g*inn[j, None] + nn[j]*h, M[j] - g*inn[j, None] + nn[j]*h], 1); tube(S, 'HeroConcrete' if tone is not None else 'HeroDark', tone if tone is not None else DARK*1.2)
            if mat == 'HeroGlass':
                bars = [M[j] + nn[j]*(h + .03)]
                for r in range(l0, l1, 3 if big else 4):
                    j2 = min(r + (3 if big else 4), l1); c4 = [M[r] - g*(inn[r] - .06) + nn[r]*.05, M[r] + g*(inn[r] - .06) + nn[r]*.05, M[j2] + g*(inn[j2] - .06) + nn[j2]*.05, M[j2] - g*(inn[j2] - .06) + nn[j2]*.05]; wl = cw.flat_wall(c4, unit(nn[r] + nn[j2])); cw.panes(wl, 5., c4[0][2], c4[2][2], 'HeroGlass', 'bare', tone=GLASS)
                    bd.bars(M[r] - g*(inn[r] - .02) + nn[r]*.08, M[r] + g*(inn[r] - .02) + nn[r]*.08, .07, .08, 'HeroSteel', STEEL*1.5)
                for d in (-.33, .33): L = M[j] + g*(inn[j]*d)[:, None] + nn[j]*.085; bd.bars(L[:-1:2], L[2::2] if len(L) % 2 else np.vstack([L[2::2], L[-1:]]), .03, .03, 'HeroSteel', STEEL*1.5)
    r = .62 if big else .44; ring_at(x, y, k*2, r, z1 - (.50 if big else .36), z1 + .13, RIB*1.03, turn); ring_at(x, y, 8, .10, z1 + .10, z1 + .50, RIB*.8, turn)


def ring_at(x, y, k, r, z0, z1, tone, turn=0.): t = turn + (np.arange(k) + .5)*2*np.pi/k; bd.prism(np.stack([x + r*np.cos(t), y + r*np.sin(t)], 1), z0, z1, 'HeroConcrete', tone, below=True)


def tube(S, mat, tone):
    """A closed bar through sections of four corners (n, 4, 3)."""
    n = len(S); mid = S.mean(1); G = []
    for i in range(4):
        j = (i + 1) % 4; Q = np.stack([S[:-1, i], S[:-1, j], S[1:, j], S[1:, i]], 1); N = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); out = Q.mean(1) - (mid[:-1] + mid[1:])/2; N = np.where(((N*out).sum(1) < 0)[:, None], -N, N); bd.quads(Q, N, mat, tone)
    for l, w in ((0, S[0].mean(0) - S[1].mean(0)), (n - 1, S[-1].mean(0) - S[-2].mean(0))): N = unit(np.cross(S[l, 2] - S[l, 0], S[l, 3] - S[l, 1])); bd.quads(S[l][None], (N if N@w > 0 else -N)[None], mat, tone)


def outline(name, grow=0.):
    x, y, k, half, *r = DOMES[name]; t = np.radians(r[2] if len(r) > 2 else 0.) + (np.arange(k) + .5)*2*np.pi/k; R = (half + grow)/np.cos(np.pi/k); return np.stack([x + R*np.cos(t), y + R*np.sin(t)], 1)


def drum(name):
    """Under a dome: the beam it sits on, and walls with wide openings that run round the corners between soft-edged piers, glass behind."""
    x, y, k, half, z0, *_ = DOMES[name]; L = outline(name); n = len(L); beam = .62
    prof = [(.02, z0 - beam), (.30, z0 - beam + .14), (.36, z0 - beam + .20), (.36, z0 - .06), (.30, z0)]
    for (g0, a), (g1, b) in zip(prof[:-1], prof[1:]):       # the beam: a lip that leans out at its foot
        A, B = outline(name, g0), outline(name, g1); Q = np.stack([np.column_stack([A, np.full(n, a)]), np.column_stack([np.roll(A, -1, 0), np.full(n, a)]), np.column_stack([np.roll(B, -1, 0), np.full(n, b)]), np.column_stack([B, np.full(n, b)])], 1); d = np.roll(A, -1, 0) - A; N = unit(np.column_stack([d[:, 1], -d[:, 0], np.full(n, (g0 - g1)/max(b - a, 1e-6)*np.linalg.norm(d[0]))])); bd.quads(Q, N, 'HeroConcrete', RIB*1.04)
    for g, h, w in ((prof[0][0], prof[0][1], -1.), (prof[-1][0], prof[-1][1], 1.)): A = np.column_stack([outline(name, g), np.full(n, h)]); lay('HeroConcrete', A, np.tile([0, 0, w], (n, 1)), [[0, j, j + 1] for j in range(1, n - 1)], A[:, :2]/3, RIB*1.04)
    top = z0 - beam + .02
    if name == 'E': solid(name, L, top); return
    if name == 'S12': bd.prism(outline(name, -.35), DEEP, top, 'HeroStone', STONE*.98, below=True); return
    sill = SILL.get(name, FLOOR); W = outline(name, -.45); tall = top - sill; peak, side, pier = sill + tall*.83, sill + tall*.60, .75
    bd.prism(outline(name, -1.15), sill - .3, top, 'HeroDark', DARK*1.6, below=True)
    for i in range(n):
        a, b = W[i], W[(i + 1) % n]; w = np.linalg.norm(b - a); u = (b - a)/w; f = np.arctan2(u[1], u[0]); c = w/2; r = .55
        arc = [(c - pier - r*(1 - np.cos(v)), side - r + r*np.sin(v)) for v in np.linspace(0, np.pi/2 - .25, 6)]; left = [(c - pier, sill - .02)] + arc + [(0., peak)]      # the edge of the opening, from the pier to the corner
        P = [(0., top)] + left[::-1] + [(w - q, h) for q, h in left] + [(w, top)]; P = [(np.clip(q, .005, w - .005), h) for q, h in P]          # a hair short, so that no end lies in the plane of the next wall
        bd.upright(P[::-1] if m.area(P) < 0 else P, a, f, 0., .34, 'HeroConcrete', FASCIA*dice.normal(1, .015), inner=FASCIA*.92)
        o = np.array([u[1], -u[0]]); G = outline(name, -.75); p, q = G[i], G[(i + 1) % n]; wl = cw.flat_wall(((*p, sill), (*q, sill), (*q, top), (*p, top)), (*o, 0)); gw = np.linalg.norm(q - p); step = gw/round(gw/1.22); cw.panes(wl, step, sill, top, 'HeroGlass', 'room' if name not in SILL else 'bare', tone=GLASS); cw.uprights(wl, step, sill, top, .06, .045, .05, 'HeroSteel', STEEL); cw.ledges(wl, step, sill + .05, .10, .05, .05, 'HeroSteel', STEEL)
        if name[0] in 'PS' and sill == FLOOR:               # the little rows of five lamps over the piers
            at = a + u*(c - .42); bd.turned(np.array([[*(a + u*c + o*.0), 0.]]), np.array([f]), -.42, .42, -.13, .02, peak + .02, peak + .06, 'HeroSteel', STEEL*2.5)
            for v in range(5): bd.turned(np.array([[*(a + u*c), 0.]]), np.array([f]), -.42 + v*.18, -.42 + v*.18 + .10, -.13, -.03, peak - .10, peak + .10, 'HeroSteel', STEEL*3)


# --- stone ----------------------------------------------------------------------------------------------------------------------------------------------
def solid(name, L, top):
    """The free-standing house in the east: eight plain stone walls, a porch on the side to the gate, a few slits."""
    W = outline(name, -.10); n = len(W)
    for i in range(n):
        a, b = W[i], W[(i + 1) % n]; w = np.linalg.norm(b - a); H = [slit(w*.76, 1.55), slit(w*.24, 1.55)] if i in (4, 5, 6, 7, 0) else []
        if i == 4: H = [slit(w*.86, 1.5)]
        stone(a, b, DEEP, top + .1, H, STONE*(1 + .01*(-1)**i), .30)
    lay('HeroStone', np.column_stack([W, np.full(n, top + .1)]), np.tile([0, 0, 1.], (n, 1)), [[0, j, j + 1] for j in range(1, n - 1)], W/6.4, STONE); a, b = W[4], W[5]; u = unit(b - a); porch(a + (b - a)*.56, np.arctan2(u[1], u[0]), [(-1.95, -1.10), (1.10, 1.95)], 1.55, 3.95, one=True)


def slit(c, z, w=.34, h=.95): return [(c - w/2, z), (c + w/2, z), (c + w/2, z + h), (c - w/2, z + h)]


def stone(a, b, z0, z1, holes=(), tone=STONE, deep=.32, glass=(.6, 3.), dark=.35):
    """A wall of slabs from a to b with windows. The holes: metres from a, height above the ground."""
    cw.clad((*a, z0), (*b, z0), (*b, z1), (*a, z1), [[(u, z - z0) for u, z in h] for h in holes], 'HeroStone', tone*dice.normal(1, .012), deep=deep, glass=glass, size=6.4, dark=dark)


def square(c, z0, w, h): return [(c - w/2, z0), (c + w/2, z0), (c + w/2, z0 + h), (c - w/2, z0 + h)]


HOLES = {0: [slit(1.8, 1.0, .22, 1.0), slit(2.7, 1.0, .22, 1.0), slit(3.4, 1.0, .22, 1.0), square(6.2, 1.0, 1.3, 1.45), slit(15.9, 1.0, .30, 1.4), square(19.0, 1.0, 1.3, 1.45), square(24.9, .04, 1.25, 2.35)], 2: [square(2.6, .04, 1.2, 2.3)], 6: [square(2.75, .04, 1.05, 2.3)],
         7: [square(15.7, 1.05, 1.5, 1.45), square(19.1, 1.05, 1.5, 1.45)], 17: [slit(3., 1.2, .8, 1.5), slit(6., 1.2, .8, 1.5), slit(9., 1.2, .8, 1.5), slit(12.4, 1.2, .8, 1.5), slit(16., 1.3, .7, 1.1), slit(20., 1.4, .6, .8), slit(23.5, 1.4, .6, .8)], 18: [square(5.6, .9, 1.9, 1.7)],
         16: [square(6., .04, 2.4, 2.6), square(12., 1.4, 1.2, 1.), square(17., 1.4, 1.2, 1.), square(22., 1.4, 1.2, 1.)], 19: [square(5.5, .04, 1.3, 2.5), square(9.2, .04, 1.3, 2.5)], 12: [square(8., .04, 2.6, 2.7), square(16., 1.4, 1.2, 1.), square(24., 1.4, 1.2, 1.), square(32., 1.4, 1.2, 1.)], 14: [square(6.5, .04, 2.6, 2.7)], 15: [square(q, .04 if q % 3 else 1.4, 2.4 if q % 3 else 1.2, 2.7 if q % 3 else 1.) for q in (6, 13, 21, 28, 36, 43, 51)]}
GRILLES = {0: (6.2, 19.0), 7: (15.7, 19.1)}               # windows with a pierced white stone before the glass
SPOUTS = {0: (2.6, 8.7, 18.1, 24.6), 7: (17.4, 1.2), 17: (4., 13., 22.), 18: (3.,), 19: (3.,)}


def storey():
    """The lower storey: walls with windows, the belt that stands out over the shadow line, terraces paved with stone."""
    B = np.array(BASE); n = len(B); O, I = cw.inset(BASE, -.13), cw.inset(BASE, .36)
    for i in range(n):
        a, b = B[i], B[(i + 1) % n]; t = STONE*(1 + .012*(-1)**i); u = unit(b - a); f = np.arctan2(u[1], u[0]); o = np.array([u[1], -u[0]])
        stone(a, b, DEEP, BELT + .02, HOLES.get(i, ()), t)
        q = [O[i], O[(i + 1) % n], I[(i + 1) % n], I[i]]
        if i == 4: q = [(-8.33, -36.93), (-4.9, -36.93), (-4.9, -36.44), (-8.33, -36.44)]
        if i == 3: q[1], q[2] = (-8.07, -36.45), (-8.56, -36.45)
        if i == 5: q[0], q[3] = (2.77, -36.93), (3.26, -36.93)
        if i == 4: bd.prism([(-8.2, -36.9), (2.9, -36.9), (2.9, -36.4), (-8.2, -36.4)], 2.0, FLOOR - .004, 'HeroStone', t); bd.prism([(-7.7, -36.88), (-4.9, -36.88), (-4.9, -36.44), (-7.7, -36.44)], BELT, WALL - .03, 'HeroStone', t, below=True); continue
        bd.prism(q, BELT, WALL, 'HeroStone', t*1.02, sides=None if i in (3, 5) else (0, 2), below=True)
        for c in GRILLES.get(i, ()): grille(a + u*c - o*.10, f, 1.3 if i == 0 else 1.5, 1.0 if i == 0 else 1.05, 1.45); bd.turned(np.array([[*(a + u*c), 0.]]), np.array([f]), -.85, .85, -.10, .05, .84 if i == 0 else .89, .985 if i == 0 else 1.035, 'HeroStone', STONE*1.08)
        for c in SPOUTS.get(i, ()): bd.turned(np.array([[*(a + u*c), 0.]]), np.array([f]), -.11, .11, -.80, -.05, 3.92, 4.16, 'HeroStone', STONE*1.02)
    bd.prism(cw.inset(BASE, .30), 3.2, FLOOR, 'HeroPave', PAVE, below=True)
    bd.prism(CORE, 6.2, 7.05, 'HeroRoof', ROOF, below=True); bd.prism(cw.inset(CORE, .25), 3.8, 6.3, 'HeroConcrete', FASCIA*.95)
    entrance()
    # porches of stone piers on the avenue and on the side to the parking place
    porch((-27.3, -45.5), 0., [(-2.5, -1.6), (.75, 1.65)], 1.75, 3.75); porch((15.4, -41.5), 0., [(-3.6, -2.7), (-.45, .45), (2.7, 3.6)], 2.3, 4.05); d = np.array(BASE[0]) - np.array(BASE[-1]); u = unit(d); porch(np.array(BASE[-1]) + u*10.6 - 0*u, np.arctan2(u[1], u[0]), [(-2.2, -1.4), (1.3, 2.1)], 1.5, 3.4)


def entrance():
    """The glass doors behind the gate, under a dark band between two domes."""
    y = -28.45; a, b = (-3.3, y), (3.6, y); bd.box(-3.5, 3.8, y - .75, y + .9, 6.55, 7.45, 'HeroSteel', STEEL*2.2); bd.box(-3.5, 3.8, y + .2, y + .5, 3.9, 6.6, 'HeroDark', DARK*2); w = cw.flat_wall(((*a, FLOOR), (*b, FLOOR), (*b, 6.6), (*a, 6.6)), (0, -1., 0)); cw.panes(w, 1.15, FLOOR, 6.56, 'HeroGlass', 'room', tone=GLASS); cw.uprights(w, 1.15, FLOOR, 6.56, .07, .05, .05, 'HeroSteel', STEEL); cw.ledges(w, 1.15, 6.3, .08, .05, .05, 'HeroSteel', STEEL)
    # the glass roof over the inner court, a grid of steel under the domes
    P = [(-2.6, -16.), (4., -16.2), (9.6, -8.), (9.6, 2.5), (-3.8, 3.)]; bd.prism(P, 6.9, 7.5, 'HeroSteel', STEEL*3); I = np.array(cw.inset(P, .22)); lo, hi = I.min(0), I.max(0); k = 1.6
    for i in range(int((hi[0] - lo[0])/k) + 1):
        for j in range(int((hi[1] - lo[1])/k) + 1):
            q = [(lo[0] + i*k + .04, lo[1] + j*k + .04), (lo[0] + i*k + k - .04, lo[1] + j*k + .04), (lo[0] + i*k + k - .04, lo[1] + j*k + k - .04), (lo[0] + i*k + .04, lo[1] + j*k + k - .04)]
            for e in range(len(I)): q = m.clip(q, I[e], I[(e + 1) % len(I)], True) if len(q) > 2 else q
            if len(q) > 2 and abs(m.area(q)) > .1: q = np.array(q); bd.prism(q, 7.45, 7.545, 'HeroDark', np.array([.05, .085, .11])*dice.normal(1, .06))


def grille(at, turn, w, z0, h):
    """A pierced white stone: slanting bars both ways in a frame."""
    c, s = np.cos(turn), np.sin(turn); P = lambda u, z, d=0.: np.stack([at[0] + np.asarray(u)*c + d*s, at[1] + np.asarray(u)*s - d*c, np.asarray(z)*1.], -1); A, B = [], []; k = .235; x0, x1, y0, y1 = -w/2 + .01, w/2 - .01, z0 + .01, z0 + h - .01
    for sign in (1, -1):
        for q in np.arange(-(w + h), w + h, k):
            # the line z = z0 + sign*(u - q) inside the frame
            u = [x0, x1, q + sign*(y0 - z0), q + sign*(y1 - z0)]; pts = sorted({(round(v, 5), round(z0 + sign*(v - q), 5)) for v in u if x0 - 1e-6 <= v <= x1 + 1e-6 and y0 - 1e-6 <= z0 + sign*(v - q) <= y1 + 1e-6})
            if len(pts) >= 2 and np.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) > .1: A.append(P(*pts[0], .012*sign)); B.append(P(*pts[-1], .012*sign))
    bd.bars(np.array(A), np.array(B), .075, .06, 'HeroConcrete', np.array([.66, .63, .56]))
    for n, (u0, z_0, u1, z_1) in enumerate(((x0, y0 + .03, x1, y0 + .03), (x0, y1 - .03, x1, y1 - .03), (x0 + .03, y0, x0 + .03, y1), (x1 - .03, y0, x1 - .03, y1))): bd.bars(P(u0, z_0, .02 + .004*(n > 1))[None], P(u1, z_1, .02 + .004*(n > 1))[None], .08, .10, 'HeroConcrete', np.array([.66, .63, .56]))


def porch(at, turn, piers, out, high, one=False):
    """Stone piers that stand out from a wall, a lintel with cut corners between them, a dark door behind. at: a point on the wall; turn: along it."""
    c, s = np.cos(turn), np.sin(turn); T = np.array([[*at, 0.]]); t = np.array([turn]); tone = lambda: STONE*dice.normal(1.01, .012)
    for a, b in piers: bd.turned(T, t, a, b, -out, .15, DEEP, high, 'HeroStone', tone())
    for (a, b), (e, f) in zip(piers[:-1], piers[1:]):
        w = e - b; k = min(.42, w*.2); z0, z1 = high*.67, high*.86; L = [(b - .02, z0 - .42), (b + .05, z0 - .42), (b + .16, z0 - .22), (b + k + .10, z0 - .06), (b + w/2, z0), (e - k - .10, z0 - .06), (e - .16, z0 - .22), (e - .05, z0 - .42), (e + .02, z0 - .42), (e + .02, z1), (b - .02, z1)]
        bd.upright(L, np.asarray(at) + np.array([s, -c])*(out - .22), turn, 0., out - .12, 'HeroStone', tone()*.98); bd.turned(T, t, b + .25, e - .25, -.07, .05, .0, 2.3, 'HeroDark', DARK*1.4); bd.turned(T, t, b + .25, e - .25, -.10, .02, 2.3, 2.38, 'HeroSteel', STEEL*2); bd.turned(T, t, (b + e)/2 - .03, (b + e)/2 + .03, -.10, .02, .02, 2.3, 'HeroSteel', STEEL*2)


def tower(x, y, turn, w, d, top, z0=3.2):
    """A square stone tower: two slabs and a back, with a dark slot between them that is closed by a pierced stone in its upper half."""
    T, t = np.array([[x, y, 0.]]), np.array([np.radians(turn)]); g = .24; s = -.35*w; tone = lambda: STONE*dice.normal(1, .012)
    bd.turned(T, t, -w/2, s - g, -d/2, d/2, z0, top, 'HeroStone', tone()); bd.turned(T, t, s + g, w/2, -d/2 + .16, d/2, z0, top + .10, 'HeroStone', tone()); bd.turned(T, t, s + g - .015, s + g + .85, -d/2 - .02, -d/2 + .2, z0, top + .02, 'HeroStone', tone()); bd.turned(T, t, s - g - .1, s + g + .1, -d/2 + .75, d/2 - .3, z0, top - .8, 'HeroStone', tone()*.95)
    bd.turned(T, t, s - g - .02, s + g + .02, -d/2 + .50, -d/2 + .78, z0, top - 1.2, 'HeroDark', np.array([.055, .038, .034])); a = np.radians(turn); f = np.array([np.sin(a), -np.cos(a)]); e = np.array([np.cos(a), np.sin(a)]); h = (top - FLOOR)*.45; grille(np.array([x, y]) + e*s + f*(d/2 - .42), a, 2*g + .02, top - 1.7 - h, h)


def towers():
    for i, (x, y, turn, w, d, top) in enumerate(TOWERS): tower(x, y, turn, w, d, top, DEEP if i in (0,) else 3.2)
    gate()


# --- the gate -------------------------------------------------------------------------------------------------------------------------------------------
BOARD = (-2.45, 1.62, -36.0, 7.75, 11.65)                 # x from, to; its face; z from, to
STROKES = """275,540 280,400 290,200 305,70 340,40 395,32 450,38 480,68 470,200 460,370 472,392 455,420 435,430 415,452 388,450 395,300 412,100 395,88 370,95 360,250 345,485 355,503 400,508 435,530 450,590 520,597
275,540 290,562 380,570 378,650 365,668 245,670 205,655 170,690 125,728 280,730 350,722 395,712 402,692
270,735 268,760 285,785 310,760 400,750 435,725 440,650 415,625 410,590 432,562 450,590
440,640 500,635 560,645 580,690 540,720 480,722 445,690 442,655|505,680 540,664 568,682 540,702 505,680|520,597 590,600 625,640 620,690 580,722
517,595 530,290 545,270 600,230 625,190 622,235 648,290|648,290 1155,290|585,600 595,375 612,352 640,347|640,347 1160,343|640,385 690,405 715,440 700,480 690,640|638,350 618,895
690,640 740,590 785,578 810,600 780,660 780,680 735,680 718,695 735,650 700,680 688,720
910,610 850,590 800,610 785,660 810,710 850,728 915,715|915,625 870,630 858,665 880,695 912,698
905,425 920,470|915,470 915,700|915,480 945,462 975,490 1003,520 980,535|980,535 980,660
980,660 1160,658 1350,648 1522,622 1480,670 1400,695 1200,710 990,715 978,740 978,870
1150,130 1165,180|1162,175 1162,650|1165,175 1200,190 1215,215 1245,230 1245,250 1220,275|1222,275 1228,650|1258,180 1264,220|1264,220 1270,650|1262,185 1300,225 1320,255 1355,275 1345,305 1330,320|1332,320 1340,645|1350,288 1540,285|1335,343 1545,342|1228,343 1266,343
513,725 502,915|502,915 640,915 695,880 700,840 660,815 610,825 588,850 615,875 620,890|578,722 572,890|572,890 620,893
700,850 730,815 780,805 820,830 822,900 850,910|700,850 705,890 740,915 800,900 822,870|755,865 785,848 810,855 790,885 755,865|800,805 830,775 868,760 850,870 862,915
1005,850 1035,815 1085,805 1125,830 1127,900 1155,910|1005,850 1010,890 1045,915 1105,900 1127,870|1060,865 1090,848 1115,855 1095,885 1060,865|1105,805 1135,775 1163,765
870,790 910,762 965,785 975,805|855,850 880,812 905,810 900,845 865,890 900,905 950,918 990,910 1003,880 980,880 940,870 940,840 975,825
1230,815 1270,770 1320,765 1325,800 1310,850 1270,850 1240,865 1255,830 1230,870|1230,870 1230,912|1230,912 1535,912|1535,912 1530,890 1490,865 1460,830 1425,825 1400,862 1350,862|1350,862 1342,700
610,920 603,1087|682,905 675,1087|910,905 907,1087|978,920 976,1087|1165,700 1163,1087|1232,915 1235,1087|688,720 685,815|915,715 910,760|1230,710 1230,815|1275,710 1275,770"""      # the lines of the writing, read off a photograph: pixels


def writing():
    """The name of the bazaar, cut into the board as single lines."""
    x0, x1, y, z0, z1 = BOARD; A, B = [], []; s = np.array([-1.])
    for q in STROKES.replace('|', '\n').split('\n'):
        P = np.array([[float(v) for v in p.split(',')] for p in q.split()]); v = (P[:, 1] - 4)/1083; l, r = 152 - 94*v, 1533 + 44*v; L = np.stack([x0 + (P[:, 0] - l)/(r - l)*(x1 - x0), z1 - v*(z1 - z0)], 1)
        if len(L) > 2:                                       # a soft curve through the points
            K = np.vstack([2*L[0] - L[1], L, 2*L[-1] - L[-2]]); t = np.linspace(0, 1, 4)[:-1, None]; L = np.vstack([.5*(2*K[i] + (K[i + 1] - K[i - 1])*t + (2*K[i - 1] - 5*K[i] + 4*K[i + 1] - K[i + 2])*t**2 + (3*K[i] - 3*K[i + 1] + K[i + 2] - K[i - 1])*t**3) for i in range(1, len(K) - 2)] + [K[-2:-1]])
        d = dice.uniform(.003, .012, len(L) - 1); L = np.clip(L, [x0 + .02, z0 + .005], [x1 - .02, z1 - .02]); A.append(np.column_stack([L[:-1, 0], np.full(len(L) - 1, y) - d + .017, L[:-1, 1]])); B.append(np.column_stack([L[1:, 0], np.full(len(L) - 1, y) - d + .017, L[1:, 1]]))
    A, B = np.vstack(A), np.vstack(B); k = np.linalg.norm(B - A, axis=1) > .004; bd.bars(A[k], B[k], .034, .040, 'HeroSteel', LINE)


def gate():
    x0, x1, y, z0, z1 = BOARD; t = lambda: STONE*dice.normal(1.02, .01); f = FLOOR - .8
    bd.box(x0, x1, y, y + .62, z0, z1, 'HeroStone', STONE*1.06); writing()
    for z in (8.45, 10.85): bd.box([x0 - .2, x1 - .1], [x0 + .1, x1 + .2], y + .2, y + .35, z, z + .22, 'HeroSteel', np.array([.36, .25, .09]))
    # left: three slabs with a slot; right: one tall slab
    bd.box(-5.05, -4.30, -35.45, -33.0, f, 14.05, 'HeroStone', t()); bd.box(-3.92, -2.50, -35.62, -32.5, f, 14.55, 'HeroStone', t()); bd.box(-3.93, -3.40, -35.80, -35.5, f, 14.35, 'HeroStone', t()*.99); bd.box(-4.4, -3.8, -34.1, -32.7, f, 13.4, 'HeroStone', t()*.95); bd.box(-4.31, -3.91, -34.55, -34.05, f, 13.0, 'HeroDark', np.array([.055, .038, .034])); grille(np.array([-4.11, -34.72]), 0., .40, 8.9, 3.9)
    bd.box(1.72, 2.62, -37.15, -34.2, f, 14.85, 'HeroStone', t())
    steps()


def steps():
    """From the pavement: ten steps up to the landing behind the low wall, eight and seven more to the gate; five beds of green beside them."""
    low, r = 1.6, .16; tone = lambda: STONE*dice.normal(1.02, .025); D = DEEP
    bd.box(-6.1, 1.7, -47.6, -42.5, D, low, 'HeroPave', PAVE)
    for i in range(9): z = low - r*(i + 1); bd.box(1.7 + .36*i, 1.7 + .36*(i + 1), -47.6, -42.5, D, z, 'HeroStone', tone()); bd.box(-6.1 - .32*(i + 1), -6.1 - .32*i, -47.6, -44.4, D, z, 'HeroStone', tone())
    y = -42.5
    for n in (8, 7):
        for i in range(n): low += r; bd.box(-2.6, 2.42 if y < -39.3 else 2.86, y, y + .33, D, low, 'HeroStone', tone()); y += .33
        if n == 8: bd.box(-2.6, 2.42, y, y + .75, D, low + .001, 'HeroPave', PAVE); y += .75
    bd.box(-4.9, 2.86, y, -36.5, 1., FLOOR - .008, 'HeroPave', PAVE)
    ramp = lambda P, zs, t=1.: bd.prism(P, D, zs, 'HeroStone', STONE*t*dice.normal(1, .01))
    ramp([(-9.4, -48.05), (1.5, -48.05), (1.5, -47.6), (-9.4, -47.6)], 2.55); ramp([(1.5, -48.05), (4.95, -48.05), (4.95, -47.6), (1.5, -47.6)], [2.55, .85, .85, 2.55]); ramp([(4.95, -48.05), (5.75, -48.05), (5.75, -47.6), (4.95, -47.6)], .85)        # the low wall on the avenue
    ramp([(2.42, -42.5), (5.0, -42.5), (5.0, -42.05), (2.42, -42.05)], [2.6, .9, .9, 2.6], .99); ramp([(5.0, -42.5), (5.7, -42.5), (5.7, -42.05), (5.0, -42.05)], .9, .99); ramp([(2.42, -42.05), (2.88, -42.05), (2.88, -39.25), (2.42, -39.25)], [2.6, 2.6, 4.15, 4.15], .98)
    for i in range(5):                                   # the beds
        y0, z = -44.38 + 1.5*i, 2.05 + .47*i; bd.box(-8.05, -2.6, y0, y0 + 1.5, D, z, 'HeroStone', STONE*.98); bd.box(-7.9, -2.75, y0 + .14, y0 + 1.36, z - .1, z + .03, 'HeroDark', np.array([.05, .036, .025])); leaves(-7.85, -2.8, y0 + .2, y0 + 1.3, z)
    fountain()


def leaves(x0, x1, y0, y1, z, k=170):
    p = np.column_stack([dice.uniform(x0, x1, k), dice.uniform(y0, y1, k), z + dice.uniform(.04, .30, k)]); a = unit(dice.normal(0, 1, (k, 3))*[1, 1, .7])*.13; b = unit(np.cross(a, dice.normal(0, 1, (k, 3))))*.09; n = unit(np.cross(a, b)); n = np.where(n[:, 2:] < 0, -n, n); bd.quads(np.stack([p - a, p + b, p + a, p - b], 1), n, 'HeroDark', GREEN*dice.uniform(.6, 1.7, (k, 1)))


def fountain():
    """The relief in the low wall: a white niche with an arch over a basin, and thin upright lines beside it."""
    x, y = .1, -48.05; w = .62; arc = [(x + w*np.cos(t), 1.25 + w*.8*np.sin(t)) for t in np.linspace(0, np.pi, 11)]; W = np.array([.62, .60, .55])
    out = [(x + w + .14, .35), (x + w + .14, 1.25)] + [(x + (w + .14)*np.cos(t), 1.25 + (w*.8 + .14)*np.sin(t)) for t in np.linspace(0, np.pi, 11)[1:-1]] + [(x - w - .14, 1.25), (x - w - .14, .35)]; ins = [(x - w, .35)] + arc[::-1] + [(x + w, .35)]; bd.upright([(u, v) for u, v in out] + ins, (0., y), 0., -.09, .02, 'HeroConcrete', W); bd.upright([(x - w, .35)] + arc[::-1] + [(x + w, .35)], (0., y), 0., -.025, .01, 'HeroConcrete', W*1.12); bd.box(x - .26, x + .26, y - .30, y + .01, .35, 1.05, 'HeroConcrete', W*.7); bd.box(x - 1.15, x + 1.15, y - .42, y + .02, .18, .36, 'HeroStone', STONE*1.05)
    for u, h in ((-1.6, 1.5), (-1.35, 1.75), (1.35, 1.75), (1.6, 1.5), (1.95, 1.1)): bd.box(x + u - .03, x + u + .03, y - .03, y + .01, .3, h, 'HeroStone', STONE*.8)


# --- round the house ------------------------------------------------------------------------------------------------------------------------------------


def ground():
    """The pavement of pale slabs up to the kerb, its bollards and lamps; the yard behind with its wall."""
    bd.prism([(-46., -51.9), (24., -51.9), (28., -54.0), (52.5, -54.0), (52.5, -30.2), (45.4, -30.2), (30., -39.), (-40., -40.), (-46., -30.)], DEEP, .02, 'HeroPave', PAVE*.92); L = [(-46., -51.9), (24., -51.9), (28., -54.0), (52.5, -54.0)]
    bd.along([(*p, 0.) for p in L], [(-.16, DEEP), (0.004, DEEP), (.004, .05), (-.16, .05)], 'HeroConcrete', np.array([.40, .385, .36]))
    x = np.arange(30.3, 51.5, 2.05); y = np.full(len(x), -53.5)
    for h0, h1, r in ((0., .12, .15), (.12, .80, .075), (.80, .84, .11), (.84, 1.02, .085)): ring.tubes(np.column_stack([x, y, 0*x + h0]), np.column_stack([x, y, 0*x + h1]), r, 'HeroSteel', STEEL*.8, 8)
    for x, y in LAMPS: lamp(x, y)
    a, b = np.array(YARD[1]), np.array(YARD[2]); W = [YARD[0], YARD[1], YARD[2]]; bd.along([(25.18, 33.5, 0.), (25.18, 52.5, 0.), (-14.4, 52.5, 0.), (-17.4, 48.9, 0.)], [(-.18, DEEP), (.18, DEEP), (.18, 3.0), (-.18, 3.0)], 'HeroStone', STONE*.95); u = unit(np.array([-29.9, 33.5]) - [-14.4, 52.5]); p = np.array([-14.4, 52.5]) + u*13.2; bd.along([(*p, 0.), (-29.75, 33.6, 0.)], [(-.18, DEEP), (.18, DEEP), (.18, 3.0), (-.18, 3.0)], 'HeroStone', STONE*.95)
    cafe()


def lamp(x, y):
    """A black post with two hanging lanterns on curled arms."""
    P = [(0., .16), (.45, .16), (.45, .10), (1.3, .085), (1.3, .06), (7.0, .045), (8.2, .03)]
    for (z0, r0), (z1, r1) in zip(P[:-1], P[1:]):
        if z1 > z0: ring.tubes(np.array([[x, y, z0]]), np.array([[x, y, z1]]), r0, 'HeroSteel', STEEL*.8, 8, r2=r1)
    for s in (-1, 1):
        t = np.linspace(0, np.pi, 9); C = np.column_stack([x + s*(.45 - .45*np.cos(t)), 0*t + y, 7.3 + .55*np.sin(t)]); bd.bars(C[:-1], C[1:], .05, .05, 'HeroSteel', STEEL*.8)
        ring.tubes(np.array([[x + s*.9, y, 6.62]]), np.array([[x + s*.9, y, 7.1]]), .13, 'HeroConcrete', np.array([.55, .53, .47]), 8, r2=.22); ring.tubes(np.array([[x + s*.9, y, 7.1]]), np.array([[x + s*.9, y, 7.34]]), .27, 'HeroSteel', STEEL*.8, 8, r2=.05)


def cafe():
    """Tables and chairs of wood on the terrace over the avenue."""
    for y, X in ((-44.35, np.arange(-34., -14.5, 3.05)), (-42.35, np.arange(-32.6, -13.5, 3.05))):
        for x in X:
            z = FLOOR; x = x + dice.normal(0, .1); t = WOOD*dice.normal(1, .1); bd.box(x - .55, x + .55, y - .36, y + .36, z + .70, z + .75, 'HeroSteel', t); bd.box(x - .05, x + .05, y - .05, y + .05, z, z + .71, 'HeroSteel', STEEL)
            for u in (-.82, .82):
                for v in (-.3, .3): p, q = x + u + dice.normal(0, .04), y + v; bd.box(p - .2, p + .2, q - .2, q + .2, z + .42, z + .47, 'HeroSteel', t*.8); bd.box(p + np.sign(u)*.18 - .02, p + np.sign(u)*.18 + .02, q - .2, q + .2, z + .40, z + .84, 'HeroSteel', t*.8); bd.box([p - .19, p + .15], [p - .15, p + .19], q - .02, q + .02, z, z + .43, 'HeroSteel', STEEL)


def hull():
    """What cars bump into. The pavement is free."""
    for q in ([(-40.3, -45.6), (-13., -45.6), (-13., -36.8), (-41.5, -26.8)], [(-13., -44.4), (-8.1, -44.4), (-8.1, -36.8), (-13., -36.8)], [(-41.5, -26.8), (-13., -36.8), (2.9, -36.8), (2.9, -26.8)], [(2.9, -39.2), (7., -41.6), (31.5, -41.6), (31.5, -26.8), (2.9, -26.8)], [(-41.5, -26.8), (34.6, -26.8), (34.6, -18.), (-50.1, -18.)], [(-50.1, -18.), (36.4, -18.), (36.4, 8.), (-51.1, 8.)], [(-51.1, 8.), (36.4, 8.), (36.4, 20.), (-41., 20.)], [(-41., 20.), (25., 20.), (25., 33.6), (-29.9, 33.6)]): m.hull_prism(q, DEEP, WALL)
    for n, (x, y, k, half, z0, z1, *t) in DOMES.items():
        a, z, _ = shape(half + .1, z0, z1, 4 if k == 8 else 3); t0 = np.radians(t[0] if t else 0.) + (np.arange(k) + .5)*2*np.pi/k; R = lambda h: [(x + h/np.cos(np.pi/k)*np.cos(v), y + h/np.cos(np.pi/k)*np.sin(v)) for v in t0]
        m.hull_prism(R(half - .1), DEEP if n in ('E', 'S12') else WALL - .01, z0)
        for i in range(len(z) - 1): m.hull_prism(R((a[i] + a[i + 1])/2), z[i] - (.01 if i else 0), z[i + 1])
    for i, (x, y, turn, w, d, top) in enumerate(TOWERS): f = np.radians(turn); c, s = np.cos(f), np.sin(f); m.hull_prism([(x + u*c - v*s, y + u*s + v*c) for u, v in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2))], DEEP if i == 0 else WALL - .01, top)
    m.hull_box(-5.05, -2.5, -35.7, -32.5, WALL - 1, 14.4); m.hull_box(1.72, 2.62, -37.15, -34.2, 0, 14.8); m.hull_box(-2.5, 1.72, -36., -35.4, 7.75, 11.65)
    m.hull_box(-6.1, 1.6, -47.6, -42.5, DEEP, 1.6); m.hull_ramp(1.6, 5.1, -47.6, -42.5, DEEP, 1.6, .02, 'x'); m.hull_ramp(-9.1, -6.1, -47.6, -44.4, DEEP, .02, 1.6, 'x'); m.hull_ramp(-2.6, 2.42, -42.5, -36.8, DEEP, 1.6, 4., 'y'); m.hull_ramp(-8.1, -2.6, -44.4, -36.8, DEEP, 2.1, 4., 'y')
    m.hull_box(-9.4, 1.6, -48.1, -47.55, DEEP, 2.55); m.hull_ramp(1.6, 5.75, -48.1, -47.55, DEEP, 2.55, .85, 'x'); m.hull_ramp(2.3, 5.7, -42.55, -42., DEEP, 2.6, .9, 'x'); m.hull_ramp(2.35, 2.9, -42., -37., DEEP, 2.6, 5., 'y')
    for at, f, P, out, h in ((((-27.3, -45.5), 0., ((-2.5, -1.6), (.75, 1.65)), 1.75, 3.75)), ((15.4, -41.5), 0., ((-3.6, -2.7), (-.45, .45), (2.7, 3.6)), 2.3, 4.05)):
        for a, b in P: m.hull_box(at[0] + a, at[0] + b, at[1] - out, at[1], DEEP, h)
    W = outline('E', -.10); a, b = W[4], W[5]; u = unit(b - a); o = np.array([u[1], -u[0]]); c = a + (b - a)*.56; e = np.array(BASE[0]) - np.array(BASE[-1]); v = unit(e); g = np.array([v[1], -v[0]]); d = np.array(BASE[-1]) + v*10.6
    for c, u, o, P, out, h in ((c, u, o, ((-1.95, -1.1), (1.1, 1.95)), 1.55, 3.95), (d, v, g, ((-2.2, -1.4), (1.3, 2.1)), 1.5, 3.4)):
        for p, q in P: m.hull_prism([tuple(c + u*s + o*k) for s, k in ((p, out), (q, out), (q, -.1), (p, -.1))], DEEP, h)
    for x, y in LAMPS: m.hull_box(x - .25, x + .25, y - .25, y + .25, DEEP, 7.)
    m.hull_box(24.9, 25.45, 33.5, 52.7, DEEP, 3.); m.hull_box(-14.5, 25.45, 52.25, 52.8, DEEP, 3.); m.hull_prism([(-14.4, 52.75), (-14.1, 52.3), (-17.1, 48.7), (-17.6, 49.1)], DEEP, 3.); m.hull_prism([(-22.9, 42.5), (-22.5, 42.1), (-29.5, 33.5), (-30., 33.6)], DEEP, 3.)


def domes():
    for k in DOMES: dome(k); drum(k)


PARTS = dict(domes=domes, storey=storey, towers=towers, ground=ground)
