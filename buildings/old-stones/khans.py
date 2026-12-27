"""The Khans' palace, Boyuk Gala street, as it stands since the repair: a long stone wing with a half basement behind a rail, at its south end the portal with a deep pointed passage to the garden and three pointed windows over it. KhansHouse: the second wing to the north (no photograph: the same stone and windows)."""
from stones import *
HX, HY = -495.19, -229.84          # the foot of the portal
hq = lambda *P: [(x - HX, y - HY) for x, y in P]
H_OUT = hq((-501.0, -205.1), (-494.4, -233.2), (-483.4, -230.6), (-487.5, -213.2), (-469.7, -209.5), (-472.3, -198.4)); H_OUT[3] = tuple(np.array(H_OUT[2]) + (np.array(H_OUT[0]) - np.array(H_OUT[1]))/way(H_OUT, 0, 1)*17.87); H_TOP, H_GATE, H_W = 8.3, 10.3, 6.9
GX, GY = -507.35, -175.45
G_OUT = [(x - GX, y - GY) for x, y in ((-509.8, -162.6), (-504.9, -188.3), (-480.0, -183.5), (-482.1, -172.7), (-493.1, -174.7), (-495.9, -159.9))]
R_ = dict(low=.20, high=.33, length=(.28, .80))
def pane(u, z=3.75, w=1.10, h=2.20):
    def f(o): o_.fill(); m.around([tuple(q) for q in m.grow(o_.poly, .012)], [(0, -.01), (.01, .022), (.16, .022), (.17, -.01)], 0., stone=.5, tone=PALE*.86, skip_foot=False)
    o_ = win(u, z, w, h, 0., 1, (.5,), (.70,), .22, sill=False); return Opening(u, z, w, h, f, o_.poly)
def cellar(u, w=1.0, h=.80): return small(u, .42, w, h, .2)
def line(n, l): return [l*(k + .5)/n for k in range(n)]
def wing(a, b, n, seed, z0=-2.4, top=H_TOP, cellars=True):
    l = np.hypot(b[0] - a[0], b[1] - a[1]); U = line(n, l); ashlar(a, b, z0, top, [pane(u) for u in U] + ([cellar(u) for u in U] if cellars else []), seed=seed, **R_)
def crown(P, z, open_=None): Q = open_ or P; k = open_ is None; coping(Q, z, out=.10, high=.20, deep=.36, closed=k, inner=z - .5); p.run(Q, [z - .42]*len(Q), [(-.03, -.02), (.05, .0), (.05, .08), (-.03, .10)], closed=k, tone=SAND*.84); lid(P, z - .42, SAND*.74)
def rail(a, b, at):
    """The iron rail on its kerb before the cellar windows; it climbs with the street. at: where the model stands in the world."""
    g = lambda q: street(q[0] + at[0], q[1] + at[1]) - street(*at) + .14
    with side(a, b) as l:
        P = lambda u: np.array(a) + (np.array(b) - np.array(a))*u/l + 1.2*np.array([(b[1] - a[1]), -(b[0] - a[0])])/l; k = max(1, round(l/2.2)); Z = [g(P(l*i/k)) for i in range(k + 1)]
        for i in range(k): m.box(l*i/k + .004, l*(i + 1)/k - .004, 1.05, 1.30, -1.4, max(Z[i], Z[i + 1]) + .02, tone=PALE*.80, bevel=.02)
        bars([(0., .06, Z[0]), (0., 1.18, Z[0]), *[(l*i/k, 1.18, Z[i]) for i in range(1, k)], (l, 1.18, Z[-1]), (l, .06, Z[-1])], .92, False)
def khans():
    P = H_OUT; A, B_ = np.array(P[0]), np.array(P[1]); W = np.hypot(*(B_ - A)); t = (B_ - A)/W; n = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(A + t*u + n*d); g, po, T = W - H_W, .25, H_GATE; c = H_W/2; D = 11.2; AX, SP = 3.70, 4.25
    with motley(.10, .18):
        wing(at_(0, 0), at_(g, 0), 6, 201)
        Q = [at_(g, 0), at_(g, po), at_(W, po), at_(W, 0)]; three = [glazed(c + k*1.32, 6.05, .92, 2.75, 'brown', (.5,), (.62,), .26, .12, False, range(12)) for k in (-1, 0, 1)]
        ashlar(Q[1], Q[2], -2.4, T, [through(c, -.6, AX, SP + .6, 1.30, .30), *three], seed=202, low=.24, high=.38, length=(.35, .9))
        with side(Q[1], Q[2]), back(-1.30):
            face(c - AX/2 - .05, c + AX/2 + .05, -.6, SP + .05, [through(c, -.6, 2.55, 3.10 + .6, .50, .20)], 'smooth', 203, .26, .38)
            plate(c, 3.50)
        ashlar(Q[0], Q[1], -2.4, T, seed=204); ashlar(at_(g, -7.), at_(g, 0), H_TOP - .5, T, seed=205, **R_); ashlar(at_(W, po), at_(W, -7.), -2.8, T, [pane(3.7), cellar(3.7)], seed=206, **R_); ashlar(at_(W, -7.), at_(g, -7.), H_TOP - .5, T, seed=207, **R_); ashlar(at_(W, -7.), P[2], -2.8, H_TOP, [pane(2.1), cellar(2.1)], seed=208, **R_)
        U = [at_(g, -7.), Q[1], Q[2], at_(W, -7.)]; coping(U, T, out=.12, high=.22, deep=.36, closed=True, inner=T - .5); lid(U, T - .42, SAND*.74)
        # the passage: three niches a side, a pointed vault, a floor that goes down to the garden
        with side(Q[1], Q[2]):
            o_, t_, n_ = m.here[-1]; d0, d1, w2 = -1.80, -(float((A - np.array(P[2]))@n) + po - .55), 1.95; long = d0 - d1; V = pointed(c, 2*w2, -1.2, 5.2, 10); sp = max(q[1] for q in V if abs(abs(q[0] - c) - w2) < .004); X = [(c - w2, sp), (c + w2, sp)] + [q for q in V if q[1] > sp + .01]
            p.around(X, [(0, d1), (0, d0)], 0., None, tone=SAND*.62, stone=.45, skip_foot=True)
            for org, t2, n2 in ((o_ + t_*(c - w2) + n_*d0, -n_, t_), (o_ + t_*(c + w2) + n_*d1, n_, -t_)): m.here.append((org, t2, n2)); face(0., long, -1.2, sp + .02, [recess(long*(k + .5)/3, -.55, 1.86, 2.5, .55, (), seed=240 + k, ring=0, floor_=False) for k in range(3)], 'rough', 209, .16, .28, (.2, .55)); m.here.pop()
            cheeks(V, pointed(c, 2.55, -1.2, 3.10 + 1.2, 10), d0, True); cheeks(V, pointed(c, 3.0, -1.2, 3.5 + 1.2, 10), d1)
        h = lambda q: street(q[0] + HX, q[1] + HY) - street(HX, HY); s = np.array(t)*1.95; q0, q1 = np.array(at_(g + c, po - .02)), np.array(at_(g + c, -D - .6)); a_, b_ = q0 + s, q1 + s; up_ = max(h(q0 - s) - h(a_), h(q1 - s) - h(b_))/3.9
        with tilt(tuple(a_), tuple(b_), h(a_) + .05, h(b_) + .05, up_) as l: paving(l, 3.9, 0., seed=212)
        # the side of the garden
        i0, i1 = P[2], P[3]; l = way(P, 2, 3); gate = float(np.dot(np.array(at_(g + c, 0)) - np.array(i0), np.array(i1) - np.array(i0))/l); ashlar(i0, i1, -2.8, H_TOP, [through(gate, -1.2, 3.0, 3.5 + 1.2, .55, .24), *[glazed(gate + k*1.32, 4.6, .92, 2.75, 'brown', (.5,), (.62,), .26, .12, False, range(12)) for k in (-1, 0, 1)], pane(9.2), pane(12.9), pane(15.8), cellar(9.2), cellar(12.9), cellar(15.8)], seed=213, **R_)
        wing(P[3], P[4], 5, 214, -3.2); wing(P[4], P[5], 3, 215, -3.4); wing(P[5], P[0], 8, 216, -3.2)
    crown(P, H_TOP, [at_(W, -6.9), *P[2:], P[0], at_(g + .1, 0)]); rail(at_(.3, 0), at_(g - .2, 0), (HX, HY))
    with side(Q[1], Q[2]): board(H_W - .75, 1.9, .55, .38, 'brown', .03); [lamp_wall(u, 3.2) for u in (.62, H_W - .62)]; [spot(c + s*(AX/2 - .22), -.55, .05) for s in (-1, 1)]
    f = np.array(at_(g + c, 0)) - n*20.; z = street(f[0] + HX, f[1] + HY) - street(HX, HY); fountain(f[0], f[1], z + .02, atan2(n[1], n[0]))
    for a in (-1, 1):
        for d in (-14.2, -25.6): q = np.array(at_(g + c, d)) + t*a*3.5; lamp_post(q[0], q[1], street(q[0] + HX, q[1] + HY) - street(HX, HY), 3.3)
        q = np.array(at_(g + c, -20.)) + t*a*4.6; bench(q[0], q[1], street(q[0] + HX, q[1] + HY) - street(HX, HY), atan2(t[1], t[0]) + pi/2)
def spot(u, d, z): m.box(u - .09, u + .09, d - .09, d + .09, z - .02, z + .10, mat='HeroIron', tone=BLACK, bevel=.01); m.box(u - .06, u + .06, d - .06, d + .06, z + .10, z + .112, mat='HeroLamp', tone=lin('ffd9a0'), bevel=0)
def plate(u, z):
    """The carved oval with writing over the inner arch: a raised rim and knots of leaves, no readable text."""
    E = lambda a, b, k=24: [(u + a*cos(q), z + b*sin(q)) for q in np.linspace(0, tau, k + 1)[:-1]]; m.solid(E(.50, .27), -.0, .028, tone=PALE*.72); m.solid(E(.45, .225), .02, .034, tone=PALE*.60)
    r = np.random.default_rng(4)
    for x in np.linspace(-.36, .36, 9):
        for y in (-.09, .05): m.solid([(u + x + r.uniform(.022, .036)*cos(q + .3) + .02*cos(2*q), z + y + .055*sin(q)) for q in np.linspace(0, tau, 9)[:-1]], .03, .046, tone=PALE*.86)
def fountain(x, y, z, turn):
    """An eight-pointed basin with blue and white tiles, a square block with a dome of water in the middle."""
    BLUE, WHITE, DEEP = np.array(lin('3d9fb4')), np.array(lin('d5dedd')), np.array(lin('24485c')); K = 16; R = lambda k, r: r if k % 2 == 0 else r*.78; Q = lambda r: [(x + R(k, r)*cos(turn + k*tau/K), y + R(k, r)*sin(turn + k*tau/K)) for k in range(K)]; O_, I_ = Q(2.55), Q(2.15)
    for P_, inside in ((O_, False), (I_[::-1], True)):
        for a, b in zip(P_, P_[1:] + P_[:1]):
            with side(a, b) as l:
                m.box(0, l, -.02, .0, z - .8, z + .62, mat='HeroPlain', tone=WHITE*.92, bevel=0); s = .24; n_ = max(2, round(l/s)); e = l/n_
                for i in range(n_):
                    for j in range(2 if not inside else 1): v = z + .10 + e*(j + .5) + (.25 if inside else 0); m.solid([(e*(i + .5) + e*.46*(1 if k % 2 == 0 else .62)*cos(k*tau/16), v + e*.46*(1 if k % 2 == 0 else .62)*sin(k*tau/16)) for k in range(16)], 0., .004, mat='HeroPlain', tone=(BLUE if (i + j) % 2 else DEEP)); m.solid([(e*(i + .5) + e*.17*cos(k*tau/8), v + e*.17*sin(k*tau/8)) for k in range(8)], .003, .007, mat='HeroPlain', tone=np.array(lin('c9b96a')))
    for a, b, c, d in zip(O_, O_[1:] + O_[:1], I_[1:] + I_[:1], I_): g = lambda q, s: (x + (q[0] - x)*s, y + (q[1] - y)*s); lid([g(a, 1.02), g(b, 1.02), g(c, .985), g(d, .985)], z + .66, lin('4a3a34'), 'HeroStone'); 
    for P_, up_ in (([(x + (q[0] - x)*1.02, y + (q[1] - y)*1.02) for q in O_], 1), ([(x + (q[0] - x)*.985, y + (q[1] - y)*.985) for q in I_][::-1], 1)):
        for a, b in zip(P_, P_[1:] + P_[:1]):
            with side(a, b) as l: m.flat([(0, z + .60), (l, z + .60), (l, z + .66), (0, z + .66)], 0., tone=np.array(lin('4a3a34')))
    for k in range(K): lid([(x, y), I_[k], I_[(k + 1) % K]], z + .46, np.array(lin('4fb3bd')), 'HeroPlain')
    m.boxes([(x, -y, z + .40)], (.95, .95, .86), 'HeroPlain', WHITE*.92, .01, turn=-turn); m.boxes([(x, -y, z + .86)], (1.08, 1.08, .07), 'HeroStone', np.array(lin('4a3a34')), .015, turn=-turn); m.turned(x, -y, [(.05, z + .88), (.04, z + 1.20), (.09, z + 1.23), (.002, z + 1.24)], 10, flat_sides=False, mat='HeroIron', tone=STEEL)
def khans_hull():
    H = m.hull_prism; P = H_OUT; A, B_ = np.array(P[0]), np.array(P[1]); W = np.hypot(*(B_ - A)); t = (B_ - A)/W; n = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(A + t*u + n*d); g = W - H_W; c = g + H_W/2; Z = -3., H_TOP + .1; w = 1.27; D = 11.4
    H([at_(0, 0), at_(g, 0), at_(g, -11.2), at_(0, -11.6)], *Z); H([tuple(P[3]), tuple(P[4]), tuple(P[5]), at_(0, -11.6)], *Z)
    for a, b in ((g, c - w), (c + w, W)): H([at_(a, .25), at_(b, .25), at_(b, -D), at_(a, -D)], *Z)
    H([at_(c - w, .25), at_(c + w, .25), at_(c + w, -D), at_(c - w, -D)], 3.1, H_TOP + .1); H([at_(g, .25), at_(W, .25), at_(W, -7.), at_(g, -7.)], H_TOP, H_GATE + .2); H([at_(.3, 1.05), at_(.3, 1.3), at_(g - .2, 1.3), at_(g - .2, 1.05)], -1.4, 1.2)
    f = np.array(at_(c, -20.)); z = street(f[0] + HX, f[1] + HY) - street(HX, HY); H([(f[0] + 2.45*cos(q), f[1] + 2.45*sin(q)) for q in np.linspace(0, tau, 9)[:-1]], z - .8, z + .66)
def house():
    P = G_OUT; L_ = [way(P, k, (k + 1) % 6) for k in range(6)]
    with motley(.10, .18):
        for k in range(6): wing(P[k], P[(k + 1) % 6], max(2, round(L_[k]/3.8)), 230 + k, -3.4)
    crown(P, H_TOP); rail(tuple(np.array(P[0]) + (np.array(P[1]) - np.array(P[0]))*.02), tuple(np.array(P[0]) + (np.array(P[1]) - np.array(P[0]))*.98), (GX, GY))
def house_hull(): P = G_OUT; Z = -3.4, H_TOP + .1; m.hull_prism([P[0], P[1], P[4], P[5]], *Z); m.hull_prism([P[1], P[2], P[3], P[4]], *Z)
