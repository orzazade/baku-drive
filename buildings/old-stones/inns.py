"""Two inns. Bukhara: closed walls, a deep pointed portal to the lane of the Multani inn, an eight-sided court with niches. The small inn (Khan inn): stairs and a high portal to Asaf Zeynalli, a low row of arches to the lane behind, a white tent over its court."""
from stones import *

# --- Bukhara inn ----------------------------------------------------------------------------------------------------------------------------
BX, BY = -454.2, -351.9          # the foot of the portal
bq = lambda *P: [(x - BX, y - BY) for x, y in P]
B_OUT = against(bq((-484.1, -359.0), (-461.7, -343.8), (-448.2, -363.7), (-470.7, -378.8))); B_IN = against(bq((-474.1, -359.4), (-467.2, -369.9), (-457.1, -363.3), (-464.1, -352.8)))
B_TOP, B_COURT = 5.1, 4.55
def bukhara():
    P = B_OUT; i = min(range(4), key=lambda k: abs((P[k][0] + P[(k + 1) % 4][0])/2 - (-454.9 - BX)) + abs((P[k][1] + P[(k + 1) % 4][1])/2 - (-353.7 - BY))); a, b = np.array(P[i]), np.array(P[(i + 1) % 4]); W = np.hypot(*(b - a)); t = (b - a)/W; n = np.array([t[1], -t[0]]); c = (np.array([0., 0.]) - a)@t; pw, po = 4.7, .75; at_ = lambda u, d: tuple(a + t*u + n*d)
    # the closed walls; the front in two parts beside the portal
    for k in range(4):
        if k == i: continue
        p0, p1 = P[k], P[(k + 1) % 4]; w = np.hypot(p1[0] - p0[0], p1[1] - p0[1]); ashlar(p0, p1, -2.2, B_TOP, [small(w*q, 2.9, .22, .85) for q in (.3, .7)], seed=10 + k, low=.30, high=.42, length=(.5, 1.05))
        with side(p0, p1): spouts([w*(j + .5)/6 for j in range(6)], B_TOP - .30)
    zs = fs.heights(-2.2, B_TOP, .30, .42, 5); ashlar(tuple(a), at_(c - pw/2, 0), -2.2, B_TOP, [small((c - pw/2)*q, 2.2, .20, .80) for q in (.80,)], seed=14, zs=zs, length=(.5, 1.05)); ashlar(at_(c + pw/2, 0), tuple(b), -2.2, B_TOP, [small((W - c - pw/2)*q, 2.2, .20, .80) for q in (.12, .5)], seed=15, zs=zs, length=(.5, 1.05))
    Q = [at_(c - pw/2, 0), at_(c - pw/2, po), at_(c + pw/2, po), at_(c + pw/2, 0)]; T = B_TOP + .55
    ashlar(Q[0], Q[1], -2.2, T, seed=16); ashlar(Q[2], Q[3], -2.2, T, seed=17); ashlar(Q[1], Q[2], -2.2, T, [recess(pw/2, .06, 3.0, 4.0, 1.5, [boards(pw/2, .06, 1.75, 2.75)], seed=18)], seed=18, zs=fs.heights(-2.2, T, .30, .42, 6), length=(.45, .95))
    with side(Q[1], Q[2]): board(pw/2, 3.02, 1.25, .36, 'brown', -1.40); m.box(pw/2 - 1.9, pw/2 + 1.9, .0, .05, 4.35, 4.42, tone=SAND, bevel=.01); lamp_wall(.45, 2.5); meter(pw - .35, 1.1, .22, .34)
    coping([at_(c - pw/2, -1.2), Q[1], Q[2], at_(c + pw/2, -1.2)], T, out=.06, high=.17, deep=.32, closed=True); lid([Q[0], Q[1], Q[2], Q[3], at_(c + pw/2, -1.2), at_(c - pw/2, -1.2)], T - .05, SAND*.8)
    ashlar(at_(c + pw/2, -1.2), at_(c - pw/2, -1.2), B_TOP - .5, T, seed=19); ashlar(Q[3], at_(c + pw/2, -1.2), B_TOP - .5, T, seed=20); ashlar(at_(c - pw/2, -1.2), Q[0], B_TOP - .5, T, seed=21)
    coping(P, B_TOP, out=.05, high=.16, deep=.34, closed=True, inner=B_TOP - .5)
    # the court: three niches on the long sides, one on each cut corner
    E = eight(B_IN, .20); C = E[::-1]
    for k in range(8):
        p0, p1 = C[k], C[(k + 1) % 8]; w = np.hypot(p1[0] - p0[0], p1[1] - p0[1]); n_ = 3 if w > 5 else 1; s = w/n_; H = []; zf = .30 + .03*(k % 2)
        for j in range(n_): u = s*(j + .5); g = min(s*.80, 2.05); H.append(recess(u, zf, g, 3.35, 1.55, [boards(u, zf + .03, .85, 1.95, 'brown', .2, 3), small(u, 2.58, .42, .42, .12)] if (j + k) % 3 else [boards(u, zf + .03, .95, 2.05, 'dark', .2, 3)], 'court', seed=30 + 5*k + j, ring=.14))
        ashlar(p0, p1, -.4, B_COURT, H, seed=40 + k, kind='court')
        with side(p0, p1): m.box(.0, w, 0., .32, -.4, .285 - .004*(k % 2), tone=PALE*.82, bevel=.02); [lamp_wall(s*j, 2.6) for j in range(1, n_)] if k % 4 == 0 else None
    ring_roof(B_OUT, E, B_COURT + .02)
    inner = [(q[0], q[1]) for q in C]; coping(inner, B_COURT, out=.05, high=.22, deep=.30, closed=True, inner=B_COURT - .2)
    slabs(E, .0, size=(.4, .8), row=(.34, .52), seed=9); m_ = np.mean(E, 0); m.turned(m_[0], -m_[1], [(.75, -.1), (.75, .55), (.85, .60), (.85, .78), (.62, .80), (.60, .62), (.002, .62)], 8, tone=PALE*.9)
    for k, (x, y) in enumerate(((2.6, 1.4), (-2.4, 2.2), (.6, -3.1))): table(m_[0] + x, m_[1] + y, 0., .4*k)
    for k in (0, 3, 5): q = np.array(E[k])*.82 + m_*.18; pot(q[0], q[1], -.05, .28, .42, 3 + k)
def table(x, y, z, turn):
    """A wooden table with two benches."""
    c, s = cos(turn), sin(turn); w = PAINT['teak']*1.25; B = lambda dx, dy, dz, sx, sy, sz: m.boxes([(x + dx*c - dy*s, -(y + dx*s + dy*c), z + dz - .012)], (sx, sy, sz), 'HeroWood', w, .008, turn=-turn); B(0, 0, .74, 1.3, .75, .05); [B(0, q, .43, 1.3, .30, .05) for q in (-.72, .72)]; [B(p_, q, .36 if q == 0 else .2, .07, .6 if q == 0 else .26, .72 if q == 0 else .42) for p_ in (-.5, .5) for q in (0, -.72, .72)]
def bukhara_hull():
    H = m.hull_prism; O_, I_ = B_OUT, eight(B_IN, .20)
    for k in range(4): a, b = np.array(O_[k]), np.array(O_[(k + 1) % 4]); t = (b - a)/np.hypot(*(b - a)); n = np.array([-t[1], t[0]]); H([tuple(a), tuple(b), tuple(b + n*4.4 - t*4.4), tuple(a + n*4.4 + t*4.4)], -2.2, B_TOP + .1)

# --- the small inn --------------------------------------------------------------------------------------------------------------------------------
SX, SY = -577.0, -539.3
sq = lambda *P: [(x - SX, y - SY) for x, y in P]
S_OUT = against(sq((-588.4, -548.5), (-572.0, -564.6), (-548.1, -548.3), (-564.2, -528.9))); S_HIGH, S_LOW = 6.6, 3.35
def inn():
    P = S_OUT; k0 = max(range(4), key=lambda k: -P[k][0] + P[k][1] - P[(k + 1) % 4][0] + P[(k + 1) % 4][1]); A, B_, C, D = [np.array(P[(k0 + j) % 4]) for j in range(4)]          # A to B_: the high front to Asaf Zeynalli; C to D: the low arches
    W = np.hypot(*(B_ - A)); t = (B_ - A)/W; n = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(A + t*u + n*d); c = W*.5; pw = 4.2; L.JOINT[:] = (.010, .013); r = dict(kind='rough', low=.20, high=.32, length=(.30, .85)); dep = 7.5; M0, M1 = at_(W, -dep), at_(0, -dep)
    win_ = lambda u: small(u, 3.1, .5, 1.25, .25)
    ashlar(at_(0, 0), at_(c - pw/2, 0), -2.2, S_HIGH, [win_(2.2), win_(c - pw/2 - 1.9), small(c - pw/2 - 2.1, .5, .7, .55)], seed=60, **r); ashlar(at_(c + pw/2, 0), at_(W, 0), -2.2, S_HIGH, [win_(1.8), win_(W - c - pw/2 - 2.4), small(4.0, .5, .7, .55)], seed=61, **r)
    for p0, p1 in ((at_(0, 0), at_(c - pw/2, 0)), (at_(c + pw/2, 0), at_(W, 0))):
        with side(p0, p1) as w_: spouts([w_*(j + .5)/4 for j in range(4)], S_HIGH - .55, .6)
    Q = [at_(c - pw/2, 0), at_(c - pw/2, .35), at_(c + pw/2, .35), at_(c + pw/2, 0)]; F = 1.75; T = S_HIGH + .45; L.JOINT[:] = (.004, .006)
    ashlar(Q[0], Q[1], -2.2, T, seed=62); ashlar(Q[2], Q[3], -2.2, T, seed=63); ashlar(Q[1], Q[2], -2.2, T, [recess(pw/2, F, 2.7, 3.9, 1.3, [boards(pw/2, F, 1.45, 2.65, 'brown', .2)], seed=64)], seed=64)
    with side(Q[1], Q[2]):
        steps(pw/2, 2.1, F - .02, 9, .29); [bars([(pw/2 + s*1.12, .05, F), (pw/2 + s*1.12, 2.6, .12)], .9, False) for s in (-1, 1)]; [board(pw/2 + s*1.72, 2.1, .62, .9, 'green', .06) for s in (-1, 1)]; [lamp_wall(pw/2 + s*1.72, 3.35) for s in (-1, 1)]
    for s in (-1, 1): q = np.array(at_(c + s*2.5, .9)); pot(q[0], q[1], 0., .26, .45, 9 + s)
    R0, R1 = at_(c + pw/2, -1.1), at_(c - pw/2, -1.1); coping([R1, Q[1], Q[2], R0], T, out=.06, high=.17, deep=.3, closed=True); lid([*Q, R0, R1], T - .05, SAND*.8); [ashlar(a, b, S_HIGH - .6, T, seed=65 + j) for j, (a, b) in enumerate(((R0, R1), (Q[3], R0), (R1, Q[0])))]
    L.JOINT[:] = (.010, .013); ashlar(at_(W, 0), M0, -2.2, S_HIGH, [win_(3.4)], seed=70, **r); ashlar(M1, at_(0, 0), -2.2, S_HIGH, [win_(3.8)], seed=71, **r); ashlar(M0, M1, S_LOW - .7, S_HIGH, [small(W*q, 4.9, .6, .9) for q in (.2, .4, .6, .8)], seed=72, **r)
    H4 = [at_(0, 0), at_(W, 0), M0, M1]; coping(H4, S_HIGH, out=.05, high=.15, deep=.3, closed=True, inner=S_HIGH - .5); lid(H4, S_HIGH - .42, SAND*.8)
    # the low part behind: arches with wood and glass to the lane in the south-east
    w = np.hypot(*(D - C)); us = [w*q for q in (.10, .27, .45, .62, .79, .93)]
    ground = lambda u: street(*(C + (D - C)*u/w + [SX, SY])) - street(SX, SY)          # the lane behind lies lower than the front
    def shopfront(u, ww, h):
        """A wide arch filled with wood: a fan of small panes above, large panes below, a panelled foot."""
        b_ = ground(u) + .12; poly = pointed(u, ww, b_, h, 10); wd = wood_of('wine')*1.25; rise = max(q[1] for q in poly if abs(abs(q[0] - u) - ww/2) < .004); hub = (u, rise - .12)
        def f(o):
            reveal(o, .55, foot=True); m.window(poly, -.30, (.25, .5, .75), (), frame=.09, wood=wd, kind=list(range(24, 32)), deep=.09); m.flat([tuple(v) for v in m.grow(poly, .05)], -.46, 'HeroDark', DARK)
            m.around([tuple(v) for v in m.grow(poly, .012)], [(0, -.01), (.01, .035), (.30, .035), (.32, -.01)], 0., stone=.30, tone=SAND*.80); m.box(u - ww/2 + .02, u + ww/2 - .02, -.29, -.21, hub[1] - .05, hub[1] + .05, mat='HeroWood', tone=wd, bevel=.008); m.box(u - ww/2 + .02, u + ww/2 - .02, -.29, -.225, b_ + .01, b_ + .60, mat='HeroWood', tone=wd*.85, bevel=.006)
            for x in np.linspace(u - ww/2, u + ww/2, 5)[:-1]: m.box(x + .09, x + ww/4 - .09, -.23, -.21, b_ + .10, b_ + .50, mat='HeroWood', tone=wd, bevel=.008)
            m.box(u - ww/2 - .02, u + ww/2 + .02, -.52, .05, b_ - .25, b_ + .004, tone=PALE*.72, bevel=.01); P_ = np.array(m.shrink(poly, .05))
            for a_ in np.linspace(.12*pi, .88*pi, 9):          # the rays of the fan, each up to the arch
                e = np.array([cos(a_), sin(a_)]); far = [((p0 - hub)[0]*g[1] - (p0 - hub)[1]*g[0])/(e[0]*g[1] - e[1]*g[0]) for p0, p1 in zip(P_, np.roll(P_, -1, 0)) for g in (p1 - p0,) if abs(e[0]*g[1] - e[1]*g[0]) > 1e-9 and 0 <= ((p0 - hub)[0]*e[1] - (p0 - hub)[1]*e[0])/(e[0]*g[1] - e[1]*g[0]) <= 1]; r_ = min(v for v in far if v > .1); m.tube([(hub[0] + e[0]*.05, -.25, hub[1] + e[1]*.05), (hub[0] + e[0]*r_, -.25, hub[1] + e[1]*r_)], .016, 4, 'HeroWood', wd)
            for q in (.35, .68): m.tube([(hub[0] + cos(a_)*ww/2*q, -.25, hub[1] + sin(a_)*ww/2*q) for a_ in np.linspace(.04*pi, .96*pi, 13)], .014, 4, 'HeroWood', wd)
        return Opening(u, b_, ww, h, f, poly)
    ashlar(tuple(C), tuple(D), -3.6, S_LOW, [shopfront(us[0], 2.75, 2.95), shopfront(us[1], 2.75, 2.95), boards(us[2], ground(us[2]) + .06, 1.75, 2.75, 'wine', .32, 4), shopfront(us[3], 2.6, 2.9), shopfront(us[4], 2.6, 2.9), shopfront(us[5], 1.9, 2.5)], seed=73, **r)
    ashlar(M0, tuple(C), -3.6, S_LOW, [small(4., 1.7, .6, .8), small(9., 1.7, .6, .8)], seed=74, **r); ashlar(tuple(D), M1, -3.6, S_LOW, [small(6., 1.7, .6, .8)], seed=75, **r); L.JOINT[:] = (.004, .006)
    LOW = [M1, M0, tuple(C), tuple(D)]; coping([M0, tuple(C), tuple(D), M1], S_LOW, out=.05, high=.15, deep=.4, closed=False, inner=S_LOW - .5); lid([M1, tuple(D), tuple(C), M0][::-1] if m.area([M1, tuple(D), tuple(C), M0]) < 0 else [M1, tuple(D), tuple(C), M0], S_LOW - .42, SAND*.8)
    with side(tuple(C), tuple(D)): [lamp_wall(u, ground(u) + 3.1) for u in ((us[0] + us[1])/2, (us[3] + us[4])/2)]; [board(u, ground(u) + 2.0, .5, .75, 'green', .05) for u in ((us[1] + us[2])/2, (us[2] + us[3])/2 + .1)]
    for q in (.18, .36, .54, .70, .86): v = C + (D - C)*q + np.array([(D - C)[1], -(D - C)[0]])/w*.55; pot(v[0], v[1], ground(w*q), .27, .4, int(q*50))
    tent(np.array([M1, M0, tuple(C), tuple(D)]), S_LOW + .35, 4.3)
def tent(P, z, high):
    """A white cloth on one mast, drawn down to eight points."""
    c = P.mean(0); E = []
    for a, b in zip(P, np.roll(P, -1, 0)): E += [c + (a - c)*.93, c + ((a + b)/2 - c)*.80]
    n = 9; K = 48; ang = [atan2(*(q - c)[::-1]) for q in E]; o = np.argsort(ang); A_ = np.array(ang)[o]; R = np.array([np.hypot(*(q - c)) for q in E])[o]; th = np.linspace(-pi, pi, K, endpoint=False); rr = np.interp(th, np.r_[A_[-1] - tau, A_, A_[0] + tau], np.r_[R[-1], R, R[0]]); V = []
    for i in range(n + 1): s = i/n; V.append(np.c_[c[0] + rr*np.cos(th)*(.03 + .97*s), c[1] + rr*np.sin(th)*(.03 + .97*s), z + high*(1 - s)**2.1 + .25*s*np.abs(np.sin(th*4 + A_[0]*4))*(s > .5)])
    V = np.array(V); X = V.reshape(-1, 3); f = np.array([(i*K + j, i*K + (j + 1) % K, (i + 1)*K + (j + 1) % K, (i + 1)*K + j) for i in range(n) for j in range(K)]); T = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); N = np.zeros_like(X); g = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); [np.add.at(N, T[:, q], g) for q in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; N = N*np.sign(N[:, 2:3] + 1e-9)
    for s in (1, -1): Y = X*[1, 1, 1] + N*.006*s; relief.add('HeroPlain', Y, N*s, T if (g[0, 2] > 0) == (s > 0) else T[:, ::-1], np.zeros((len(Y), 2)), np.tile(np.array(lin('dcdad2'))*(1. if s > 0 else .8), (len(Y), 1)), who='tent')
    up_, lo_ = X + N*.006, X - N*.006          # the hem closes the two sides
    for k in (n*K, 0):
        for j in range(K): a, b = k + j, k + (j + 1) % K; q = np.array([lo_[a], lo_[b], up_[b], up_[a]]); e = q[:2].mean(0) - np.r_[c, z]; e[2] = 0; e *= 1 if k else -1; e /= np.linalg.norm(e); w_ = np.cross(q[1] - q[0], q[2] - q[0]); relief.add('HeroPlain', q, np.tile(e, (4, 1)), np.array([(0, 1, 2), (0, 2, 3)]) if w_@e > 0 else np.array([(0, 2, 1), (0, 3, 2)]), np.zeros((4, 2)), np.tile(np.array(lin('dcdad2')), (4, 1)), who='tent')
    m.tube([(c[0], -c[1], z - .8), (c[0], -c[1], z + high*.5), (c[0], -c[1], z + high + .5)], .05, 8, 'HeroIron', STEEL)
def inn_hull():
    P = S_OUT; m.hull_prism(P, -3.6, S_LOW + .1); k0 = max(range(4), key=lambda k: -P[k][0] + P[k][1] - P[(k + 1) % 4][0] + P[(k + 1) % 4][1]); A, B_ = np.array(P[k0]), np.array(P[(k0 + 1) % 4]); t = (B_ - A)/np.hypot(*(B_ - A)); n = np.array([-t[1], t[0]]); m.hull_prism([tuple(A), tuple(B_), tuple(B_ + n*7.5), tuple(A + n*7.5)], -2.2, S_HIGH + .1); W = np.hypot(*(B_ - A)); at_ = lambda u, d: tuple(A + t*u - n*d); m.hull_prism([at_(W/2 - 2.1, 0), at_(W/2 - 2.1, .35), at_(W/2 + 2.1, .35), at_(W/2 + 2.1, 0)][::-1], -2.2, S_HIGH + .6)
    for i in range(9): m.hull_prism([at_(W/2 - 1.07, .33 + .29*i), at_(W/2 - 1.07, .35 + .29*(i + 1)), at_(W/2 + 1.07, .35 + .29*(i + 1)), at_(W/2 + 1.07, .33 + .29*i)][::-1], -1.2, 1.73 - i*1.73/9)
