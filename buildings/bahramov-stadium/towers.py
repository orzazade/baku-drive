"""The two square towers at the ends of the bowl: they grow slimmer upwards, a crown of stalactites, balconies, windows with six corners, a mast with a winged figure; the gates between towers and main stand."""
import numpy as np
import shape as sh, ring, mason, carve, finestone as fs
import curtain as cw
from curtain import unit
from ring import tubes
from wall import LIME, look, trim, box, bars, balcony, reveal, IRON, SILVER, FLOOR, leaves, console, on, along, under
import bowl
CX, CY = sh.TOWER; FOOT = -10.8; TOP = 12.0; BIG = -3.5
OCHRE, WOOD, DIM = np.array([.40, .24, .10]), np.array([.17, .085, .035]), np.array([.022, .028, .040]); BRONZE = np.array([.06, .24, .19])


def half(z): return np.interp(z, [FOOT - 3., TOP, 30.], [4.52, 3.65, 3.65])


def face(cx, k):
    """One side of the tower: u from -1 to 1 times 4 m is squeezed to its width at that height, d stands on its leaning surface."""
    a = k*np.pi/2; c, s = np.round(np.cos(a)), np.round(np.sin(a))
    def f(P, N):
        P, N = np.asarray(P, float), np.asarray(N, float); h = half(P[:, 2]); u = P[:, 0]*h/4.; d = P[:, 1] + h; lean = (4.52 - 3.65)/(TOP - FOOT + 3.)*(P[:, 2] < TOP); n = N[:, 1]; Nz = N[:, 2] + lean*n; return np.column_stack([cx + u*c + d*s, CY + u*s - d*c, P[:, 2]]), np.column_stack([N[:, 0]*c + n*s, N[:, 0]*s - n*c, Nz])
    return f


def side(cx, k, kind, seed):
    """kind: 'field' towards the pitch, 'in' towards the main stand, 'out' towards the seats, 'road' to the south."""
    mason.warp = face(cx, k); H, W = [], []
    six = np.array([[0, 1.32], [1.10, .62], [1.10, -.62], [0, -1.32], [-1.10, -.62], [-1.10, .62]])*[1.05, 1.]; six = six[::-1] + [0, 9.75]
    if kind in ('field', 'road'): H.append(six)
    if kind != 'out': W = [(0, 1.30, .95, 2.25, True), (0, 5.95, .80, 1.15, False), (0, BIG + .02, 1.0, 2.1, True)]
    else: W = [(0, 1.30, .95, 2.25, True), (0, 5.95, .55, 1.15, False), (0, 9.2, .55, 1.15, False)]
    if kind == 'in': W += [(.0, 9.2, .55, 1.15, False), (-1.3, FOOT + .1, 1.05, 2.2, True), (1.5, FOOT + .1, .95, 2.2, True)]
    if kind == 'road': W = W[:2] + [(0, -6.2, .8, 1.3, False)]
    H += [np.array([[u - w/2, z], [u + w/2, z], [u + w/2, z + h], [u - w/2, z + h]]) for u, z, w, h, _ in W]
    zs = np.r_[FOOT - 3., FOOT - 1.6, np.linspace(FOOT - .3, TOP, 57)]; fs.wall(-4, 4, FOOT - 3., TOP, holes=H, zs=zs, length=(.48, 1.05), look=look, seed=seed, core=None, deep=FOOT - .4)
    for (u, z, w, h, d) in W:
        q = np.array([[u - w/2, z], [u + w/2, z], [u + w/2, z + h], [u - w/2, z + h]]); reveal(q, .34); grey = z < FOOT + 1; carve.plate(q, [], -.40, -.33, bevel=0, mat='HeroDark', tone=[.40, .40, .37] if grey else DIM, rim=False, side=False)
        if not grey: carve.edge(q, [(-.09, -.33), (-.09, -.26), (0, -.26), (0, -.33)], 0., 'HeroSteel', OCHRE); bars([[u - w/2 + .06, -.28, z + h*g] for g in ((.38, .72) if d else (.5,))], [[u + w/2 - .06, -.28, z + h*g] for g in ((.38, .72) if d else (.5,))], .022, OCHRE)
    if kind in ('field', 'road'):
        carve.edge(six, [(-.24, -.3), (-.24, .0), (-.20, .05), (-.05, .05), (-.05, .11), (.10, .11), (.14, .04), (.14, -.02)], 0., tone=LIME*1.05); carve.tiles([carve.inset(six, -.2)], -.28, lambda P: np.column_stack([(P[:, 0] + 2)/24 + .1, .52 + (P[:, 1] - 8.4)/6]), 'HeroGlass', (.55, .7, .9)); box(-1.45, 1.45, [(-.02, 8.28), (.10, 8.28), (.16, 8.36), (-.02, 8.40)], trim()[0]) if False else None
    balcony(0, 1.28, 1.75, .85)
    if kind == 'road': h = carve.gothic(0, 3.0, FOOT + .3, -5.6, 1.5, 9); carve.edge(h, [(-.10, .0), (-.08, .06), (.0, .06), (.02, .0)], 0., tone=LIME*1.02)
    crown(k); mason.warp = None
    # the body behind the stones
    f = face(cx, k); z = np.linspace(FOOT - 3., TOP + .1, 9)
    for a, b in zip(z[:-1], z[1:]):
        for u0, u1 in zip(np.linspace(-4, 4, 5)[:-1], np.linspace(-4, 4, 5)[1:]):
            if any(h[:, 0].min() < u1 and h[:, 0].max() > u0 and h[:, 1].min() < b and h[:, 1].max() > a for h in H): continue
            P, N = f(np.array([[u0, -.066, a], [u1, -.066, a], [u1, -.066, b], [u0, -.066, b]]), np.tile([0, 1., 0], (4, 1))); bowl.quad('HeroStone', [P], LIME*.5, up=N[0])


def crown(k):
    """Hanging stalactites, a plain band, small spikes, niches, a band of leaves."""
    n = 9; p = 8./n
    for i in range(n + 1):
        c = -4 + i*p; T = trim()[0]*(1.02 - .05*(i % 2)); S = []
        for z, w, d in ((11.62, .02, .02), (11.85, .10, .07), (12.2, .20, .16), (12.55, .30, .27), (12.56, .34, .30), (12.9, .40, .40), (13.15, .42, .44), (13.45, .445, .46)):
            d *= 1 + .02*(k % 2)          # the corner pieces of two sides share no face
            lo, hi = max(-4., c - w), min(4., c + w); lo2, hi2 = max(-4. - d*0, c - w*.55), min(4., c + w*.55)
            if i == 0: lo = lo2 = -4. - d
            if i == n: hi = hi2 = 4. + d
            k_ = -w*.45 if i in (0, n) else -.12; S.append([[lo, k_ if i == 0 else -.12, z], [lo, d*.55, z], [lo2, d, z], [(lo2 + hi2)/2, d*1.12, z], [hi2, d, z], [hi, d*.55, z], [hi, k_ if i == n else -.12, z]])
        S = np.array(S)[1 if i in (0, n) else 0:]; W = mason.warp(S.reshape(-1, 3), np.tile([0, 1., 0], (S.shape[0]*7, 1)))[0].reshape(S.shape); ring.loft(W, 'HeroStone', T, skip=(6,))
    for i in range(n):                                         # the pointed hollow between two of them, a curl below
        c = -4 + (i + .5)*p; box(c - .20, c + .20, [(-.05, 12.9), (.10, 13.0), (.30, 13.47), (-.05, 13.47)], LIME*.80); t = np.linspace(0, 1, 13)
        for s in (-1, 1): r = .15*(1 - .75*t); a = np.pi/2 + s*7.5*t; carve.edge(np.stack([c + s*.13 + r*np.cos(a), 12.05 + r*np.sin(a)], 1), [(-.03, -.12), (0, .04), (.03, -.12)], .0, tone=LIME*1.05, shut=False, ends=True)
    q = lambda prof: bands(prof)
    q([(-.5, 11.6), (-.09, 11.6), (-.02, 11.96), (.004, 12.0), (-.06, 12.03), (-.06, 13.5), (-.5, 13.5)]); q([(-.1, 13.44), (.50, 13.44), (.52, 13.50), (.52, 13.94), (.632, 14.0), (.632, 14.03), (.43, 14.03), (.43, 14.1), (-.1, 14.1)]); m = 24; g = 8.9/m
    for i in range(m): c = -4.45 + (i + .5)*g; box(c - .06, c + .06, [(.50, 13.72), (.60, 13.90), (.62, 14.02), (.50, 14.02)], trim()[0]); box(c - .13, c + .13, [(.50, 13.94), (.62, 13.94), (.62, 14.04), (.50, 14.04)], trim()[0])
    H = [carve.gothic(-4.45 + (i + .5)*g, g*.60, 14.08, 14.24, .12, 4) for i in range(m)]
    for a in range(0, m, 8): u0, u1 = -4.45 + a*g, -4.45 + (a + 8)*g; u0 -= .244*(a == 0); u1 += .244*(a + 8 == m); P = [[u0, 14.02], [u1, 14.02], [u1, 14.45], [u0, 14.45]]; carve.plate(P, H[a:a + 8], .50, .63, bevel=0, tone=trim()[0], rim=False); carve.plate(P, [], .44, .50, bevel=0, tone=LIME*.55, rim=False, side=False)
    q([(-.1, 14.45), (.64, 14.45), (.70, 14.50), (.70, 14.82), (.80, 14.92), (.80, 15.08), (.70, 15.10), (-.30, 15.12), (-.30, 14.9)])
    for i in range(m): c = -4.6 + (i + .5)*9.2/m; carve.edge([[c - .13, 14.53], [c, 14.72], [c + .13, 14.53]], [(-.03, -.08), (0, .035), (.03, -.08)], .70, tone=LIME*1.08, shut=False, ends=True)
    h = 4.72; L = [[-h - .0, .66, 15.10], [h, .66, 15.10]]; bars([[-h, .66, z] for z in (15.22, 16.02)], [[h, .66, z] for z in (15.22, 16.02)], .02, IRON); x = np.linspace(-h, h, 62); bars(np.column_stack([x, 0*x + .66, 0*x + 15.1]), np.column_stack([x, 0*x + .66, 0*x + 16.0]), .010, IRON, 4)


def bands(prof):
    """A band round the top, mitred at the corners (the wall is 8 m wide in these axes, 7.3 m in truth)."""
    P = np.array(prof); k = 4./3.65; S = np.array([[[e*(4. + d*k) if abs(e) == 1 else e*4., d, z] for d, z in P] for e in np.linspace(-1, 1, 7)]); W = mason.warp(S.reshape(-1, 3), np.tile([0, 1., 0], (S.shape[0]*len(P), 1)))[0].reshape(S.shape); ring.loft(W, 'HeroStone', np.repeat(trim(6)[:, None], len(P), 1), caps=False, skip=(len(P) - 1,))


def big(cx, e):
    """The large balcony over the foot, on brackets, along the side to the pitch and the side to the stand."""
    o = 1.55; s = -e; h = float(half(BIG)); x0, x1 = cx - s*(h + .3), cx + s*(h + o); y0, y1 = CY - h - o, CY + h - .4; L = np.array([[x0, y0], [x1, y0], [x1, y1]]); hh = h - .03
    for P in ([[x0, y0], [x1, y0], [x1, CY - hh], [x0, CY - hh]], [[cx + s*hh, CY - hh], [x1, CY - hh], [x1, y1], [cx + s*hh, y1]]):
        P = np.array(P); ring.loft(np.array([np.column_stack([P, np.full(4, z)]) for z in (BIG - .26, BIG)]), 'HeroStone', LIME*.95)
    A = []; Q = [[x0, CY - hh], *L.tolist(), [cx + s*hh, y1]]; Q = np.array(Q); d = .10; I = np.array([[x0 + s*d, CY - hh], [x0 + s*d, y0 + d], [x1 - s*d, y0 + d], [x1 - s*d, y1 - d], [cx + s*hh, y1 - d]])
    for j, (a, b) in enumerate(zip(I[:-1], I[1:])):
        tubes([[*a, BIG + z] for z in (.10, .86, 1.02)], [[*b, BIG + z] for z in (.10, .86, 1.02)], [.02, .018, .034], 'HeroSteel', IRON, 6); w = np.hypot(*(b - a)); n = max(2, int(w/.18)); f = np.linspace(0, 1, n + 1)[:, None]; X = (a + (b - a)*f)[min(j, 1):]; thick = np.where(np.arange(n + 1) % 4 == 0, .024, .010)[min(j, 1):]; tubes(np.column_stack([X, np.full(len(X), BIG)]), np.column_stack([X, np.full(len(X), BIG + 1.)]), thick, 'HeroSteel', IRON, 5)
        g = max(1, int(round(n/4)))                             # garlands
        for i in range(g): t = np.linspace(i/g, (i + 1)/g, 8)[:, None]; Y = np.column_stack([a + (b - a)*t, BIG + .88 - .24*np.sin(np.pi*np.linspace(0, 1, 8))]); tubes(Y[:-1], Y[1:], .032, 'HeroSteel', IRON*1.3, 5)
    for k, us in ((0, (-3.0, -.4, 2.2) if e < 0 else (3.0, .4, -2.2)), (3 if e > 0 else 1, (-3.2, -1.1, 1.0, 3.0))):
        mason.warp = face(cx, k)
        for u in us: T = trim()[0]; box(u - .19, u + .19, [(-.02, BIG - 1.75), (.10, BIG - 1.72), (.20, BIG - 1.5), (.18, BIG - 1.25), (.30, BIG - 1.05), (.36, BIG - .80), (.30, BIG - .64), (.80, BIG - .62), (1.10, BIG - .70), (1.18, BIG - .60), (1.18, BIG - .26), (-.02, BIG - .26)], T); box(u - .11, u + .11, [(1.0, BIG - .88), (1.12, BIG - .88), (1.18, BIG - .68), (.94, BIG - .68)], T*1.05)
        mason.warp = None


def head(cx):
    """The flat roof, a small round room with a dome, the mast and the figure with two wings."""
    ring.loft(np.array([np.column_stack([cx + 1.45*r*np.cos(np.arange(16)*np.pi/8), CY + 1.45*r*np.sin(np.arange(16)*np.pi/8), np.full(16, z)]) for r, z in ((1.08, 15.05), (1.08, 15.4), (1., 15.45), (1., 17.4), (1.12, 17.5), (1.12, 17.75), (.96, 17.8), (.90, 18.3), (.70, 18.85), (.36, 19.2), (.16, 19.35), (.16, 20.0))]), 'HeroStone', LIME)
    for i in range(8): a = i*np.pi/4 + np.pi/8; bowl.boxes([[cx + 1.36*np.cos(a), CY + 1.36*np.sin(a)]], [[np.cos(a), np.sin(a)]], .55, .10, 15.9, 17.1, 'HeroDark', DIM)
    tubes([[cx, CY, 19.9], [cx, CY, 27.4]], [[cx, CY, 27.4], [cx, CY, 29.6]], [.17, .03], 'HeroSteel', [.55, .55, .54], 12, r2=[.11, .02])
    for i in range(6): a = i*np.pi/3; tubes([[cx + .15*np.cos(a), CY + .15*np.sin(a), 20.]], [[cx + .11*np.cos(a), CY + .11*np.sin(a), 27.3]], .035, 'HeroSteel', [.38, .38, .38], 5)
    W = np.array([[.05, 27.55], [.25, 28.0], [.42, 28.75], [.75, 29.2], [1.25, 29.75], [1.45, 30.1], [1.40, 29.5], [1.25, 29.2], [1.22, 28.95], [1.05, 28.7], [1.02, 28.45], [.82, 28.25], [.80, 28.0], [.55, 27.85], [.98, 27.75], [.75, 27.55], [.35, 27.5], [.45, 27.2], [.30, 27.25], [.10, 27.05]])
    for s in (-1, 1):
        for a in (0,):                                       # two wings, a little turned to each other
            c, q = np.cos(.25*s), np.sin(.25*s); P = W*[s, 1]; b = lambda o: np.column_stack([cx + P[:, 0]*c - o*q, CY + P[:, 0]*q + o*c, P[:, 1]]); ring.loft(np.array([b(-.035), b(.035)]), 'HeroSteel', BRONZE)
    tubes([[cx, CY, 27.2], [cx, CY, 27.9]], [[cx, CY, 27.9], [cx, CY, 28.35]], [.14, .10], 'HeroSteel', BRONZE, 8, r2=[.10, .07])


def yard(e):
    """The low wall from the bowl to the tower, and the gate between tower and stand; its leaves stand open."""
    p, n = sh.WALL.at(np.array([e*sh.END])); p = p[0]; y = CY + 3.4; g = sh.SOUTH; T = g + 3.35; h = float(half(-7.)); xs = sorted((p[0], e*(CX + h - .1))); w = xs[1] - xs[0]; m = (xs[0] + xs[1])/2; q = np.array([(p[0], p[1]), (e*(CX + h - .1), CY + 2.)]); d = q[1] - q[0]; L = np.hypot(*d); t = d/L; k = np.array([-t[1], t[0]]); k = k if k[1] > 0 else -k
    # u runs to the right for one who looks at the wall from outside
    u = np.array([-k[1], k[0]]); c = q.mean(0)
    def f(P, N): P, N = np.asarray(P, float), np.asarray(N, float); return np.column_stack([c + P[:, :1]*u + P[:, 1:2]*k, P[:, 2]]), np.column_stack([N[:, :1]*u + N[:, 1:2]*k, N[:, 2]])
    mason.warp = f; fs.wall(-L/2, L/2, g - 3., T, look=look, length=(.45, 1.), seed=90 + e, low=.36, high=.42, core=None, deep=g - .4); box(-L/2, L/2, [(-.6, g - 3.), (-.065, g - 3.), (-.065, T), (-.6, T)], LIME*.8); n_ = max(2, int(L/1.2))
    for i in range(n_): a, b = -L/2 + i*L/n_, -L/2 + (i + 1)*L/n_; box(a, b, [(-.62, T), (.09, T), (.12, T + .05), (.12, T + .16), (-.25, T + .22), (-.65, T + .16)], trim()[0]); box(a, b, [(-.02, T - 1.02), (.13, T - .97), (.17, T - .89), (.13, T - .77), (.13, T - .62), (-.02, T - .58)], trim()[0])
    mason.warp = None
    x0, x1 = 47.7, CX - h                                     # the way in
    with mason.at(e*(x0 + x1)/2, 98.7, 2):
        r = (x1 - x0)/2; T = g + 3.7
        for s in (-1, 1):
            c = s*(r - .1); w = .5
            for z in np.arange(g - 1.8, T, .45): col, o = look(1, None, None, mason.rng); box(c - w - o[0], c + w + o[0], [(-.5, z), (.5 + o[0], z), (.5 + o[0], min(T, z + .45)), (-.5, min(T, z + .45))], col[0]) if T - z > .05 else None
            for o, z0, z1 in ((.06, 0, .12), (.02, .12, .26), (.10, .26, .38), (.17, .38, .54), (.05, .54, .62)): box(c - w - o, c + w + o, [(-.5 - o, T + z0), (.5 + o, T + z0), (.5 + o, T + z1), (-.5 - o, T + z1)], trim()[0])
    a = r - .75                                              # one leaf along each side, open to the yard
    for s in (-1, 1):
        X = e*(x0 + x1)/2 + s*a
        def f(P, N, X=X, s=s): P, N = np.asarray(P, float), np.asarray(N, float); return np.column_stack([X - s*P[:, 1], 98.9 + P[:, 0], P[:, 2]]), np.column_stack([-s*N[:, 1], N[:, 0], N[:, 2]])
        mason.warp = f; leaves(a/2, g + .1, g + 3.5, a, step=.14, ends=True); mason.warp = None


def build():
    for e in (-1, 1):
        for k in range(4): side(e*CX, k, {0: 'field', 1: 'out' if e > 0 else 'in', 2: 'road', 3: 'in' if e > 0 else 'out'}[k], 200 + 10*e + k)
        r = 3.44; bowl.quad('HeroStone', [[[e*CX - r, CY - r, 15.115], [e*CX + r, CY - r, 15.115], [e*CX + r, CY + r, 15.115], [e*CX - r, CY + r, 15.115]]], LIME*.9)      # the flat top
        big(e*CX, e); head(e*CX); yard(e)
