"""Two small mosques. Seyid Yahya Murtuza: a low box of stone with a high pointed portal at its left end and a flat dome behind. Khidir: a tall block of many-coloured stones on a slope, round merlons, a door up the steps."""
from stones import *
import worn

# --- Seyid Yahya Murtuza mosque, Asaf Zeynalli street ----------------------------------------------------------------------------------------------
MX, MY = -613.4, -593.15          # the foot of the portal
mq = lambda *P: [(x - MX, y - MY) for x, y in P]
M_OUT = mq((-615.4, -593.0), (-603.6, -593.9), (-602.4, -579.2), (-614.1, -578.2)); M_TOP, M_PORTAL, M_WIDE, M_OUTW = 4.25, 5.35, 3.65, .22
def murtuza():
    A, B_ = np.array(M_OUT[0]), np.array(M_OUT[1]); W = np.hypot(*(B_ - A)); t = (B_ - A)/W; n = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(A + t*u + n*d); w, o = M_WIDE, M_OUTW; T = M_PORTAL
    lat = lambda u, z=.05, a=.46, b=.78: screen(u, z, a, b, 0., .12, .115)
    ashlar(at_(w, 0), at_(W, 0), -2.6, M_TOP, [small(w + .55 - w, 2.35, .34, .58, .16), lat(.68, .22), lat(3.35, -.22), lat(6.9, -.62, .42, .70)], seed=101, low=.24, high=.36, length=(.35, .8))
    Q = [at_(0, 0), at_(0, o), at_(w, o), at_(w, 0)]; bk = -2.3; ashlar(at_(0, bk), Q[1], -2.6, T, seed=102); ashlar(Q[2], at_(w, bk), M_TOP - .4, T, seed=103); ashlar(Q[2], Q[3], -2.6, M_TOP - .4, seed=106); c = w/2
    door_ = boards(c, .22, .98, 2.05, 'teak', .10, 0, False, 1.7)
    ashlar(Q[1], Q[2], -2.6, T, [recess(c, .06, 2.20, 4.15, 1.75, [door_], seed=104, ring=.24, low=.30, high=.42, courses=True)], seed=104, zs=fs.heights(-2.6, T, .30, .42, 9), length=(.4, .85))
    with side(Q[1], Q[2]):
        # the frame round the arch: a thin raised line; blocks where the arch starts
        for x0, x1, z0, z1 in ((.30, .36, .1, 4.72), (w - .36, w - .30, .1, 4.72), (.30, w - .30, 4.72, 4.79)): m.box(x0, x1, -.02, .028, z0, z1, tone=SAND*.80, bevel=.010)
        for s in (-1, 1):
            m.box(c + s*1.09 - .13, c + s*1.09 + .13, -.30, .055, 2.62, 2.74, tone=PALE*.86, bevel=.02); m.box(c + s*.90 - .22, c + s*.90 + .22, -1.72, -.10, .05, .52, tone=SAND*.84, bevel=.03)
        with back(-1.75):
            for g, d in ((.24, .030), (.44, .018)): m.around([tuple(q) for q in m.rect(c, .98 + 2*g, .22, 2.42 + g)], [(0, -.01), (.01, d), (.06, d), (.07, -.01)], 0., stone=.6, tone=SAND*.90, skip_foot=True)
            with back(-.078): medal(c, 1.42)
        m.box(c - .52, c + .52, -1.80, -1.42, .05, .20, tone=SAND*.72, bevel=.02)
    coping([at_(0, bk), Q[1], Q[2], at_(w, bk)], T, out=.05, high=.16, deep=.34, closed=True); lid([Q[1], Q[2], at_(w, bk), at_(0, bk)], T - .05, SAND*.8); ashlar(at_(w, bk), at_(0, bk), M_TOP - .4, T, seed=105)
    ashlar(B_, M_OUT[2], -2.6, M_TOP, [small(4., 2.3, .5, .7), small(9., 2.3, .5, .7)], seed=107, low=.24, high=.36); ashlar(M_OUT[2], M_OUT[3], -2.2, M_TOP, seed=108, low=.24, high=.36); ashlar(M_OUT[3], at_(0, bk), -2.2, M_TOP, [small(5., 2.4, .5, .7)], seed=109, low=.24, high=.36)
    coping([at_(w, 0), tuple(B_), M_OUT[2], M_OUT[3], at_(0, bk)], M_TOP, out=.07, high=.15, deep=.34, closed=False, inner=M_TOP - .4); lid([at_(w, 0), tuple(B_), M_OUT[2], M_OUT[3], at_(0, bk), at_(w, bk)], M_TOP - .35, SAND*.8)
    d = at_(6.9, -5.6); m.turned(d[0], -d[1], [(3.05, M_TOP - .4), (3.05, M_TOP + .22), (2.95, M_TOP + .30), (2.7, M_TOP + .30)], 8, tone=SAND*.9); dome(d[0], d[1], 2.72, M_TOP + .30, 1.75, 11, lantern=False, size=(.38, .6))
    # the strip before it and the two long stones along the street
    for a, b, z in strip_():
        r = np.random.default_rng(int(a*7 + 9)); u = a
        with side(at_(0, 0), at_(1, 0)): m.box(a + .01, b - .01, .3 if a < 3 else .05, 1.77, z - 2.3, z - .50, tone=SAND*.6, bevel=0)
        while u < b - .3:
            l = min(r.uniform(1.0, 1.7), b - u); l = b - u if b - u - l < .4 else l
            with side(at_(0, 0), at_(1, 0)): m.box(u, u + l - .012, 1.75, 2.22, z - 2.2, z - .15, tone=SAND*r.uniform(.72, .88), bevel=.02); m.box(u, u + l - .012, 1.72, 2.28, z - .145, z, tone=PALE*r.uniform(.80, .90), bevel=.025)
            u += l
        with side(at_(0, 0), at_(1, 0)): m.box(b - .14, b + .03, .3 if a < 3 else .02, 1.76, z - .9, z - .408, tone=PALE*.74, bevel=.008)
        slabs([at_(a, o + .02 if a < 3 else .02), at_(a, 1.74), at_(b, 1.74), at_(b, o + .02 if a < 3 else .02)], z - .42, size=(.4, .8), row=(.35, .5), seed=int(a) + 3)
M_UP = .18          # so high the mosque stands over the street at its portal (over_street in place.json): the street climbs to the west and must stay below the floor of the niche
def strip_():
    """Pieces of the paved strip before the mosque: from, to, height of the long stones; each lies just over the street of the game and .42 under its stones."""
    A, B_ = np.array(M_OUT[0]), np.array(M_OUT[1]); t = (B_ - A)/np.hypot(*(B_ - A)); n = np.array([t[1], -t[0]]); out = []
    for a, b in ((.45, 4.0), (4.02, 8.2), (8.22, 12.0)): out.append((a, b, max(street(*(A + t*u + n*d + [MX, MY])) for u in (a, b) for d in (0., 1.7)) - street(MX, MY) - M_UP + .03 + .42))
    return out
def medal(u, z):
    """The carved middle of the door."""
    w = wood_of('teak')*.80
    for k, (a, b, d) in enumerate(((.15, .22, .034), (.115, .175, .046), (.06, .10, .058))): m.solid([(u + a*cos(q)*(1 + .10*cos(8*q)), z + b*sin(q)*(1 + .10*cos(8*q))) for q in np.linspace(0, tau, 33)[:-1]], .0, d, mat='HeroWood', tone=w*(1 + .25*k))
    for s in (-1, 1): m.solid([(u + .05*cos(q), z + s*.36 + .10*sin(q)) for q in np.linspace(0, tau, 13)[:-1]], .0, .036, mat='HeroWood', tone=w); m.solid([(u + .022*cos(q), z + s*.52 + .06*sin(q)) for q in np.linspace(0, tau, 9)[:-1]], .0, .034, mat='HeroWood', tone=w)
def murtuza_hull():
    H = m.hull_prism; A, B_ = np.array(M_OUT[0]), np.array(M_OUT[1]); W = np.hypot(*(B_ - A)); t = (B_ - A)/W; n = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(A + t*u + n*d); w, o = M_WIDE, M_OUTW; c = w/2
    H([at_(w, 0), tuple(B_), M_OUT[2], M_OUT[3], at_(0, -2.3), at_(w, -2.3)], -2.6, M_TOP + .15); H([at_(0, -1.75), at_(0, o), at_(c - 1.1, o), at_(c - 1.1, -1.75)], -2.6, 5.5); H([at_(c + 1.1, -1.75), at_(c + 1.1, o), at_(w, o), at_(w, -1.75)], -2.6, 5.5); H([at_(0, -2.3), at_(0, -1.75), at_(w, -1.75), at_(w, -2.3)], -2.6, 5.5); H([at_(c - 1.1, -1.75), at_(c - 1.1, o), at_(c + 1.1, o), at_(c + 1.1, -1.75)], 4.2, 5.5); H([at_(c - 1.1, -1.75), at_(c - 1.1, o), at_(c + 1.1, o), at_(c + 1.1, -1.75)], -2.6, .06)
    d = at_(6.9, -5.6); H([(d[0] + 2.6*cos(q), d[1] + 2.6*sin(q)) for q in np.linspace(0, tau, 9)[:-1]], M_TOP, M_TOP + 1.5)
    for a, b, z in strip_(): H([at_(a, 1.74), at_(a, 2.25), at_(b, 2.25), at_(b, 1.74)], z - 2.2, z); H([at_(a, .0), at_(a, 1.74), at_(b, 1.74), at_(b, .0)], z - 2.2, z - .42)

# --- Khidir mosque ---------------------------------------------------------------------------------------------------------------------------------
KX, KY = -705.8, -570.0           # the corner to the lane, at the foot
K_OUT = [(x - KX, y - KY) for x, y in ((-709.3, -562.2), (-705.8, -570.0), (-697.7, -567.0), (-699.6, -563.9), (-701.5, -564.9), (-704.1, -559.6))]; K_TOP, K_SILL = 6.0, 1.62
def khidir():
    P = K_OUT; L.JOINT[:] = (.009, .012); r = dict(kind='rough', low=.17, high=.31, length=(.22, .70)); W = way(P, 0, 1); V = way(P, 1, 2)
    with motley(), worn.faces(lambda z: z > -.6, 77, step=.14, swell=.020, pits=.6):
        ashlar(P[0], P[1], -2.4, K_TOP, [framed(1.55, K_SILL, 1.30, 2.45, [boards(1.55, K_SILL + .02, .86, 2.02, 'brown', .12, 3)], .14, seed=121, foot=True), screen(4.35, .42, .40, .34, 0., .10, .10)], seed=120, **r)
        win_ = lambda u: framed(u, 1.95, .98, 1.32, [pierced(u, 2.10, .60, 1.02)], .13, seed=int(u*9))
        ashlar(P[1], P[2], -2.4, K_TOP, [win_(2.05), win_(5.55), screen(3.75, 4.75, .80, .66, 0., .10, .115), small(3.95, .10, .58, .80, .25)], seed=123, **r)
        for k in range(2, 6): ashlar(P[k], P[(k + 1) % 6], -2.0, K_TOP, seed=124 + k, **r)
    L.JOINT[:] = (.004, .006)
    with side(P[1], P[2]): m.box(1.3, 6.4, -.02, .05, 3.62, 3.70, tone=SAND*.70, bevel=.015)
    with side(P[0], P[1]): board(W - .95, 2.75, .52, .36, 'green', .03); lamp_wall(2.9, 3.6)
    p.run(P, [K_TOP]*6, [(-.08, -.03), (.0, -.028), (.06, .02), (.13, .10), (.13, .17), (.05, .20), (-.34, .20), (-.34, -.06)], closed=True, tone=SAND*.86); lid(P, K_TOP - .02, SAND*.72)
    for k in range(6): merlons(P[k], P[(k + 1) % 6], K_TOP + .20, seed=130 + k)
    # the steps and the landing before the door; a low wall closes the landing to the lane
    with side(P[0], P[1]):
        slab = PALE*.82; m.box(-.15, 2.45, .0, 1.62, -1.6, K_SILL - .05, tone=SAND*.74, bevel=.02); m.box(-.15, 2.45, .0, 1.66, K_SILL - .048, K_SILL, tone=slab, bevel=.015); n_ = 10
        for i in range(n_): m.box(2.45 + .30*i, 2.45 + .30*(i + 1) + .02, .0, 1.62 - .004*(i % 2) - .002, -1.6, K_SILL - (i + 1)*K_SILL/n_*.96, tone=slab*(1 - .012*(i % 4)), bevel=.014)
        m.box(-.15, 2.6, 1.36, 1.62, K_SILL, K_SILL + .62, tone=SAND*.80, bevel=.02); m.box(-.20, 2.65, 1.31, 1.67, K_SILL + .62, K_SILL + .74, tone=PALE*.86, bevel=.025)
def khidir_hull():
    H = m.hull_prism; P = K_OUT; Z = -2.4, K_TOP + .6; H([P[0], P[1], P[4], P[5]], *Z); H([P[1], P[2], P[3], P[4]], *Z); W = way(P, 0, 1); a = np.array(P[0]); t = (np.array(P[1]) - a)/W; n = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(a + t*u + n*d)
    H([at_(-.15, 0), at_(-.15, 1.62), at_(2.45, 1.62), at_(2.45, 0)], -1.6, K_SILL); H([at_(-.15, 1.34), at_(-.15, 1.64), at_(2.6, 1.64), at_(2.6, 1.34)], -1.6, K_SILL + .7)
    for i in range(10): H([at_(2.45 + .3*i, 0), at_(2.45 + .3*i, 1.62), at_(2.78 + .3*i, 1.62), at_(2.78 + .3*i, 0)], -1.6, K_SILL - (i + 1)*K_SILL/10*.96)
