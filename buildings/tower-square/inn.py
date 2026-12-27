"""The inn of Gasim bey on the south side of the square (OpenStreetMap w299418022): low blank walls, a portal with carpets, a dome, chimneys, and the yard beside it with the open pavilion under a metal dome."""
from house import *
OX, OY = -490., -484.
q = lambda *P: [(x - OX, y - OY) for x, y in P]
A, B, C, D = q((-508.0, -481.3), (-491.3, -503.7), (-471.7, -489.1), (-488.5, -466.8))          # west, south, east, north; the front to the square runs from D to A
TOP, F = 5.5, 1.12; PLAN = [A, B, C, D]
G = lambda P: street(P[0] + OX, P[1] + OY) + 17.7
def lattice(u, z0, w=.62, h=1.15, deep=.16):
    """A small pointed window behind an iron lattice of stars."""
    poly = [tuple(v) for v in m.point(u, w, z0, z0 + h, 6, 55., .8)]
    def f(o):
        reveal(o, deep + .04); m.flat(m.grow(poly, .02), -deep, 'HeroPane', (.45, .45, .45), uv=np.array([(.02 + .08*(x - u + w/2)/w, .02 + .1*(y - z0)/h) for x, y in m.grow(poly, .004)]))
        for k in range(-6, 7):
            for s in (-1, 1):
                a = np.array([u - w/2, z0 + h/2 + k*.18 - s*w/2]); b = np.array([u + w/2, z0 + h/2 + k*.18 + s*w/2]); lo, hi = z0 + .01, z0 + h - .22; t = [(z - a[1])/(b[1] - a[1]) for z in (lo, hi)]; t0, t1 = max(0, min(t)), min(1, max(t))
                if t1 - t0 > .05: v, y = a + (b - a)*t0, a + (b - a)*t1; m.tube([(v[0], -.05, v[1]), (y[0], -.05, y[1])], .009, 4, 'HeroIron', BLACK)
    return Opening(u, z0, w, h, f, poly)
def front():
    L_ = np.hypot(A[0] - D[0], A[1] - D[1]); up = 14.2          # the portal, from the north corner
    H = [lattice(u, F + 1.0) for u in (2.6, 6.6, 19.0, 22.4)]; zs = fs.heights(-.6, TOP, .27, .36, 3); t = (np.array(A) - D)/L_; o = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(np.array(D) + t*u + o*d)
    p0, p1 = up - 2.5, up + 2.5; ashlar(D, at_(p0, 0), -.6, TOP, H[:2], seed=3, zs=zs); ashlar(at_(p1, 0), A, -.6, TOP, [lattice(h.u - p1, h.z0) for h in H[2:]], seed=4, zs=zs)
    # the portal stands out a metre
    P = [at_(p0, 0), at_(p0, 1.0), at_(p1, 1.0), at_(p1, 0)]; ar = [tuple(v) for v in m.point(2.5, 1.9, F, F + 3.05, 8, 55., .8)]
    def fill(o_):
        p.around([tuple(v) for v in m.grow(ar, .0013)], [(0, -1.16), (0, 0)], 0., both=False, stone=.42); m.flat(m.grow(ar, .08), -1.12, 'HeroDark', DARK); w = WOODS[1]
        for s in (-1, 1): m.box(2.5 + s*.48 - .42, 2.5 + s*.48 + .42, -1.09, -1.03, F + .02, F + 2.1, mat='HeroWood', tone=w, bevel=.01); [m.box(2.5 + s*.48 - .42, 2.5 + s*.48 + .42, -1.035, -1.02, F + z, F + z + .07, mat='HeroIron', tone=BLACK, bevel=0) for z in (.35, 1.1, 1.8)]
    ashlar(P[0], P[1], -.6, TOP + .15, seed=5); ashlar(P[1], P[2], -.6, TOP + .15, [Opening(2.5, F, 1.9, 3.05, fill, ar)], seed=6, zs=fs.heights(-.6, TOP + .15, .27, .36, 6)); ashlar(P[2], P[3], -.6, TOP + .15, seed=7)
    with side(P[1], P[2]): m.around(m.grow(ar, .10), [(0, 0), (.02, .03), (.12, .03), (.14, 0)], 0., stone=.5); m.box(1.3, 3.7, -1.0, .12, F - .2, F + .012, mat='HeroPave', tone=SAND*.85, bevel=.01)
    lid([at_(p0, .0), at_(p0, 1.), at_(p1, 1.), at_(p1, 0.)][::-1], TOP + .1, SAND*.85); coping([at_(p0, -.4), P[1], P[2], at_(p1, -.4)], TOP + .15, out=.07, high=.18, deep=.3, closed=False)
    for k, u in ((1, .62), (4, 4.38)):          # carpets left and right of the gate
        
            with side(P[1], P[2]): carpet([(u - .5, .05, F + .75), (u + .5, .05, F + .75), (u + .5, .05, F + 2.75), (u - .5, .05, F + 2.75)], k)
    # the stone bench of a terrace in front, a step over the square
    Q = [at_(-.2, -.1), at_(-.2, 3.1), at_(L_ + .2, 3.1), at_(L_ + .2, -.1)]
    with side(Q[1], Q[2]) as W: n = 18; [m.box(W*i/n + .004, W*(i + 1)/n - .004, -.42, .0, -.9, F - .008, tone=PALE*(.88 + .04*(i % 3)), bevel=.02) for i in range(n)]
    for a, b in ((Q[0], Q[1]), (Q[2], Q[3])):
        with side(a, b) as W: m.box(*((.0, W - .42) if a == Q[0] else (.42, W)), -.42, .0, -.9, F - .024, tone=PALE*.9, bevel=.02)
    slabs(Q[::-1] if m.area(Q) < 0 else Q, F - .035, size=(.5, .9), row=(.4, .6), seed=8, tint=.95)
    with side(D, A) as W: lamp_wall(up - 3.2, F + 3.1); lamp_wall(up + 3.2, F + 3.1); lamp_wall(23.6, F + 3.)
    for i, u in enumerate((3.9, 8.6, 17.9, 24.)): pot(*at_(u, 2.6), F - .03, .3, .5, 60 + i, square=i % 2 == 0)
    bench(*at_(5.2, .5), F - .03, atan2(t[1], t[0]), 1.7); bin_(*at_(10.2, .6), F - .03)
def rest():
    walls(PLAN, -1.6, TOP, {2: [lattice(u, F + 1.2) for u in (4., 9., 14., 19., 24.)]}, seed=20, open_=(3,)); roof(PLAN, TOP, out=.07, high=.17)
    c = np.mean(PLAN, 0); u = unit_(np.array(D) - A); v = unit_(np.array(B) - A); z = TOP - .42
    for i, (a, b, r) in enumerate(((5.6, -5.8, 3.1), (-6., -6.4, 1.6), (-6.5, 6.2, 1.7), (6.4, 6.6, 1.7))): dome(*(c + u*a + v*b), r, z, high=r*.72, seed=22 + i, lantern=i > 0)
    for a, b in ((1.2, -7.6), (2.6, -7.6), (-2., 7.4)): x, y = c + u*a + v*b; m.boxes([(x, -y, z + 1.05)], (.62, .62, 2.1), 'HeroPlain', WHITE*1.05, .01, turn=-atan2(u[1], u[0])); m.boxes([(x, -y, z + 2.14)], (.74, .74, .10), 'HeroPlain', WHITE*.8, .01, turn=-atan2(u[1], u[0]))
    skylight(*(c + v*.3), z, 5., 9., atan2(v[1], v[0]), h=1.2)          # the glass roof over the yard inside
unit_ = lambda v: np.array(v, float)/np.linalg.norm(v)
def pavilion():
    """Four arches under a metal dome over the sunken yard; a pale cloth is stretched over the yard, a rail with scrolls runs round it."""
    c = np.array(q((-475.4, -476.2))[0]); u = unit_(np.array(C) - D); v = np.array([-u[1], u[0]]); v = v if v@(c - np.mean(PLAN, 0)) > 0 else -v; h = 1.95; z0, top = -1.4, 4.35; g = .05
    R = [tuple(c + u*a*h + v*b*h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; R = R if m.area(R) > 0 else R[::-1]; ar = [tuple(w) for w in m.point(h, 2.35, z0 + .3, g + 3.15, 8, 52., .8)]
    def fill(o_): p.around([tuple(w) for w in m.grow(ar, .0013)], [(0, -.62), (0, 0)], 0., both=False, stone=.42)
    for i in range(4):
        a, b = R[i], R[(i + 1) % 4]; ashlar(a, b, z0, top, [Opening(h, z0 + .3, 2.35, g + 2.85 - z0, fill, ar)], seed=40 + i, zs=fs.heights(z0, top, .3, .42, 41))
        with side(a, b) as W: m.around(m.grow(ar, .02), [(0, 0), (.01, .05), (.26, .05), (.28, 0)], 0., stone=.4)
        with side(b, a) as W: f = [(W - x, y) for x, y in ar][::-1]; ashlar_in(W, f, z0, top - .25, 50 + i)
    lid(R, top - .26, SAND*.6, up=False); coping(R, top, out=.12, high=.22, deep=.5, closed=True, inner=top - .1); lid(R, top - .06, SAND*.8)
    m.turned(c[0], -c[1], [(1.72, top + .1), (1.72, top + .22), (1.62, top + .26), (1.18, top + 1.55), (.42, top + 1.95), (.10, top + 2.02), (.10, top + 2.14), (.16, top + 2.26), (.10, top + 2.4), (.002, top + 2.62)], 8, flat_sides=True, mat='HeroPlain', tone=WHITE*.62)
    # the yard: cloth, kerb, rail
    s = np.array(D) + u*.6; Y = [tuple(np.array(D) + u*a + v*b) for a, b in ((2.2, .9), (13.6, .9), (13.6, 8.4), (2.2, 8.4))]; Y = Y if m.area(Y) > 0 else Y[::-1]; gz = max(G(w) for w in Y) + .12; n = 12
    X, T = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); Y_ = np.array(Y); xy = ((1 - X)*(1 - T))[..., None]*Y_[0] + (X*(1 - T))[..., None]*Y_[1] + (X*T)[..., None]*Y_[2] + ((1 - X)*T)[..., None]*Y_[3]; zz = gz + .22 - .16*np.sin(pi*X)*np.sin(pi*T) + .05*np.abs(np.sin(X*pi*6)); V = np.stack([xy[..., 0], -xy[..., 1], zz], -1).reshape(-1, 3); i = (np.arange(n)[:, None]*(n + 1) + np.arange(n)).ravel(); Fc = np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)])
    m.put('HeroPlain', V, np.tile([0, 0, 1.], (len(V), 1)), Fc, V[:, :2]/2, WHITE*.95)
    for i, (a, b) in enumerate(zip(Y, Y[1:] + Y[:1])):
        with side(a, b) as W: m.box(*((-.18, W + .18) if i % 2 else (.05, W - .05)), -.05, .18, gz - 1.6, gz + .16, tone=SAND*.9, bevel=.015); bars([(x, .07, gz + .16) for x in np.linspace(0, W, max(2, round(W/1.9) + 1))], .95, True, .16)
def ashlar_in(W, f, z0, z1, seed):
    """The inner side of a thin wall with an arch in it."""
    fs.wall(.62, W - .62, z0, z1, .62, [f], look=look('smooth', seed), seed=seed, bevel=.004, sink=.006, core=(.0, .0))
def build(): front(); rest(); pavilion()
def hull():
    H = m.hull_prism; H(PLAN, -3., TOP + .15); L_ = np.hypot(A[0] - D[0], A[1] - D[1]); t = (np.array(A) - D)/L_; o = np.array([t[1], -t[0]]); a_ = lambda u, d: tuple(np.array(D) + t*u + o*d); H([a_(11.7, 1.), a_(11.7, -.5), a_(16.7, -.5), a_(16.7, 1.)], -3., TOP + .3); H([a_(-.2, 3.1), a_(-.2, -.1), a_(L_ + .2, -.1), a_(L_ + .2, 3.1)], -3., F - .03)
    c = np.array(q((-475.4, -476.2))[0]); u = unit_(np.array(C) - D); v = np.array([-u[1], u[0]]); v = v if v@(c - np.mean(PLAN, 0)) > 0 else -v; H([tuple(c + u*a*1.95 + v*b*1.95) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -3., 5.8); H([tuple(np.array(D) + u*a + v*b) for a, b in ((2., .7), (13.8, .7), (13.8, 8.6), (2., 8.6))], -3., 1.3)
