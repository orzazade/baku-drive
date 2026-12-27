"""All that turns with the bars, and the lower fork that slides."""
import numpy as np
import mesh
from mesh import q, circle, unit, spline, fillet, frame, ANG
from photo import R as RP
from wheels import FRONT

RAKE = 26.3; S, C = np.sin(RAKE * ANG), np.cos(RAKE * ANG)
AXIS = np.array([0, S, C]); PIVOT = np.array([0, -.3754, .90]); LEG = .1010; LEAD = -.028      # fork legs: how far to the side and before the steering axis
M = np.array([[1., 0, 0], [0, C, S], [0, -S, C]])                                              # columns: left, back, up along the axis
TRAVEL = .150; TA = -.6542                                                                      # height of the axle on the axis
to_world = lambda p: np.asarray(p, float) @ M.T + PIVOT


def two(part, f):
    """The same on both sides."""
    k = len(part.items); f(); part.mirrored(k)


def grip_line(): return np.array([(.170, -.236, 1.1500), (.215, -.209, 1.1500), (.250, -.188, 1.1485), (.310, -.159, 1.1435), (.385, -.123, 1.1370)])


def bars(p):
    # fork outer tubes and the two clamps
    p.at(PIVOT, M)
    def leg():
        p.at(to_world((LEG, LEAD, 0)), M)
        p.turned('GoldFork', [(.0215, -.3880), (.0262, -.3880), (.0266, -.3865), (.0266, -.3600), (.0258, -.3585), (.0258, -.3500), (.0266, -.3485), (.0266, -.3330), (.0258, -.3310), (.0252, -.3180), (.0238, -.3120), (.0238, .1200)], 40, 25); p.turned('CastSilver', [(.0239, .1200), (.0239, .1950), (.0215, .1970)], 36, 25)
        p.turned('Rubber', [(.0200, -.3905), (.0245, -.3905), (.0250, -.3880), (.0212, -.3860)], 32); p.turned('Deep', [(0, -.3875), (.0215, -.3875)][::-1], 24)
        p.turned('CastSilver', [(.0225, .1960), (.0225, .2010), (.0200, .2030), (.0120, .2030), (.0110, .2010), (0, .2010)], 28); p.turned('Zinc', [(.0055, .2005), (.0055, .2060), (0, .2060)], 6)
    two(p, leg)
    def clamp(z0, z1, mat, waist):
        p.at(PIVOT, M); a = []
        L = LEG
        for t in np.linspace(-60, 90, 9) * ANG: a.append((L + .0330 * np.cos(t), LEAD + .0330 * np.sin(t)))
        a += [(L * .45, LEAD + .044), (.034, .034), (0, .037)]
        b = [(-x, y) for x, y in a[::-1]][1:]; c = [(-L * .55, LEAD - waist), (0, LEAD - waist - .004), (L * .55, LEAD - waist)]
        p.slab(mat, np.array(a + b + c), z0, z1, .003, [circle(.0238, 28, (L, LEAD)), circle(.0238, 28, (-L, LEAD))], 32, k=2)
    clamp(-.164, -.136, 'EngineBlack', -.004); clamp(.1600, .1840, 'CastSilver', .006)
    p.at(PIVOT, M); p.turned('EngineBlack', [(.0165, -.136), (.0165, .185)], 24); p.turned('Zinc', [(.0190, .1840), (.0190, .1900), (.0165, .1935), (.0100, .1935), (.0100, .1910), (0, .1910)], 8, 20)
    for x in (LEG - .034, -LEG + .034): p.bolt((x, LEAD - .004, -.166), (0, 0, -1), .008, 'button')
    for s in (1, -1):
        for z in (-.157, -.143): p.bolt((s * (LEG + .005), LEAD - .0345, z), (0, -1, 0), .006, 'button')
    def cuff():
        p.at(to_world((LEG, LEAD, 0)), M); p.turned('CastSilver', [(.0240, -.170), (.0335, -.170), (.0350, -.1685), (.0350, -.1315), (.0335, -.130), (.0240, -.130)], 40, 30); p.at()
    two(p, cuff)
    # risers and the bar
    p.at()
    B = np.array([(0, -.287, 1.094), (.050, -.287, 1.094), (.105, -.276, 1.107), *grip_line()]); B = fillet(B, [0, .03, .05, .05, .06, 0, 0, 0], 5, False); B = np.vstack([B[:0:-1] * [-1, 1, 1], B]); p.tube('Frame', B, .0112, 18)
    def riser():
        x = .034; p.at((x, -.287, 1.094), frame((1, 0, 0), M[:, 2]))
        o = np.array([(-.022, -.034), (.022, -.034), (.021, -.012), (.0205, .010), (.012, .0205), (-.012, .0205), (-.0205, .010), (-.021, -.012)]); p.slab('CastSilver', fillet(o, .005), -.014, .014, .002, [circle(.0111, 24)], 30)
        for y in (-.0155, .0155):
            for z in (-.007, .007): p.bolt((y, .0170, z), (0, 1, 0), .006, 'allen')
        p.at()
    two(p, riser)
    p.at((0, -.287, 1.094), frame((0, 0, 1))); p.box('CastSilver', (0, 0, .0165), (.062, .016, .005), .002); p.at()
    # left and right: grips are made in the throttle part (right) and here (left)
    grip(p, 1); ends(p, 1); ends(p, -1)
    mirrors(p); guards(p); left_switch(p); right_switch(p); brake_master(p); clutch_perch(p); cables(p)


def along(t):
    """Point on the left bar at x = t and the direction outwards."""
    g = grip_line(); y = np.interp(t, g[:, 0], g[:, 1]); z = np.interp(t, g[:, 0], g[:, 2]); d = unit(g[4] - g[3] if t > .25 else g[3] - g[2] if t > .22 else g[2] - g[1]); return np.array([t, y, z]), d


def seat_on(side, t, up=(0, 0, 1)):
    """Axes on the bar: x towards the front, y up, z outwards along the bar."""
    p, d = along(t); p = p * [side, 1, 1]; d = d * [side, 1, 1]; f = unit(np.cross(np.array(up, float), d)) * side; f = f if f[1] < 0 else -f; u = unit(np.cross(d, f)); u = u if u[2] > 0 else -u
    return p, np.stack([f, u, d], -1)


def grip(p, side):
    o, A = seat_on(side, .312); p.at(o, A); L = .062
    p.turned('Rubber', [(.0114, -L - .002), (.0225, -L - .002), (.0245, -L), (.0245, -L + .003), (.0215, -L + .006), (.0172, -L + .012), (.0166, -L + .020), (.0166, L - .010), (.0175, L - .007), (.0205, L - .004), (.0208, L - .001), (.0195, L), (.0114, L)], 36, 40)
    if mesh.FAR: p.at(); return
    for i in range(9):                                                                           # short slanted ribs, turning about from row to row
        for j in range(14):
            a = 2 * np.pi * (j + (i % 2) / 2) / 14; z = -L + .024 + i * .0113; n = np.array([np.cos(a), np.sin(a), 0]); t = np.array([-np.sin(a), np.cos(a), 0]); c = n * .0166 + [0, 0, z]; d = t * .0030 * (1 if i % 2 else -1) + [0, 0, .0040]; p.tube('Rubber', [c - d, c, c + d], [.0007, .0012, .0007], 5)
    p.at()


def ends(p, side):
    o, A = seat_on(side, .386); p.at(o, A); p.turned('Plastic', [(.0112, -.010), (.0185, -.010), (.0190, -.008), (.0184, .020), (.0190, .024), (.0190, .030), (.0170, .034), (0, .034)], 32); p.bolt((0, 0, .034), (0, 0, 1), .006, 'button'); p.at()


def mirrors(p):
    def one():
        base = along(.195)[0]
        p.at(base, seat_on(1, .195)[1]); p.turned('EngineBlack', [(.0112, -.013), (.0175, -.013), (.0185, -.011), (.0185, .011), (.0175, .013), (.0112, .013)], 26)
        p.box('EngineBlack', (.0185, 0, 0), (.008, .030, .022), .002); p.bolt((-.001, .013, 0), (0, 1, 0), .005, 'button'); p.at()
        a = base + [0, .004, .014]; p.at(a, np.eye(3)); p.turned('Rubber', [(.0115, 0), (.0150, .001), (.0150, .016), (.0135, .018), (.0135, .0265), (.0115, .0275), (.0095, .044), (.0075, .046), (.0060, .046)], 24); p.turned('Zinc', [(.0085, .0165), (.0142, .0170), (.0142, .0182), (.0085, .0185)], 6); p.at()
        t = a + [0, 0, .030]; stem = fillet(np.array([t, t + [.013, .012, .050], (.262, t[1] + .040, 1.262), (.316, t[1] + .070, 1.289)]), [0, .024, .05, 0], 6, False); p.tube('Frame', stem, .0052, 12)
        e = stem[-1]; d = unit(stem[-1] - stem[-2]); p.tube('Plastic', [e - d * .020, e - d * .018, e + d * .010, e + d * .024], [.0062, .0085, .0105, .0085], 16)
        # head: outline seen from the front, bulging forward; glass looks back and a little in
        O = np.array([(.4715, 1.350), (.456, 1.3625), (.386, 1.3585), (.3237, 1.2930), (.3346, 1.2775), (.397, 1.2700), (.4665, 1.3350)]); O = (O - [.397, 1.318]) * [1.05, 1.0]
        yaw, pitch = 20 * ANG, 8 * ANG; c = np.array([.397, t[1] + .104, 1.323])
        Rz = np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1.]]); Rx = np.array([[1, 0, 0], [0, np.cos(pitch), np.sin(pitch)], [0, -np.sin(pitch), np.cos(pitch)]]); K = Rz @ Rx
        B = np.stack([K @ [1., 0, 0], K @ [0, 0, 1.], K @ [0, -1., 0]], -1); p.at(c, B)
        ring = mesh.even(fillet(O, .007, 4), q(64, 20)); S_ = []
        for k, z in ((1., -.0040), (1.012, .0), (1.0, .010), (.93, .022), (.78, .032), (.52, .038), (.2, .040)): S_.append(np.c_[ring * k, np.full(len(ring), z)])
        p.loft('Plastic', S_, 'b'); g = mesh.even(fillet(O, .006, 4), q(64, 20)) * .975
        p.loft('Plastic', [np.c_[ring, np.full(len(ring), -.0040)], np.c_[g, np.full(len(ring), -.0040)], np.c_[g, np.full(len(ring), -.0020)]], ''); v, f = mesh.fill([g]); p.add('MirrorGlass', np.c_[v, np.full(len(v), -.0021)], f[:, ::-1]); p.at()
    two(p, one)


GUARD = [  # from the bar end round the front to the inner end: x, y, then heights of foot, lower edge, ridge, upper field, top
    (.4270, -.1050, 1.1180, 1.1220, 1.1370, 1.1480, 1.1540), (.4350, -.1400, 1.1100, 1.1160, 1.1400, 1.1540, 1.1600), (.4375, -.1850, 1.1040, 1.1100, 1.1420, 1.1600, 1.1680), (.4300, -.2300, .0, 0, 0, 0, 0), (.4080, -.2640, 0, 0, 0, 0, 0), (.3680, -.2890, 0, 0, 0, 0, 0), (.3250, -.3040, 0, 0, 0, 0, 0), (.2820, -.3120, 0, 0, 0, 0, 0), (.2420, -.3150, 0, 0, 0, 0, 0), (.2080, -.3120, 0, 0, 0, 0, 0)]
_H = [(1.0990, 1.1060, 1.1450, 1.1700, 1.1810), (1.0970, 1.1030, 1.1470, 1.1800, 1.2000), (1.0960, 1.1020, 1.1490, 1.1870, 1.2170), (1.0970, 1.1020, 1.1500, 1.1880, 1.2235), (1.1000, 1.1050, 1.1500, 1.1840, 1.2100), (1.1080, 1.1130, 1.1490, 1.1780, 1.1960), (1.1180, 1.1220, 1.1480, 1.1700, 1.1800)]
GUARD = [g if i < 3 else (*g[:2], *_H[i - 3]) for i, g in enumerate(GUARD)]


def guards(p):
    def one():
        G = np.array(GUARD); n = q(55, 10); t = np.linspace(0, 9, n); G = np.stack([np.interp(t, np.arange(10), G[:, j]) if j > 5 else (lambda c: np.interp(t / 9, np.linspace(0, 1, len(c)), c))(spline(G[:, j:j + 1], 12)[:, 0]) for j in range(7)], 1); d = unit(np.gradient(G[:, :2], axis=0)); o = np.stack([-d[:, 1], d[:, 0]], -1); o *= np.sign((o * (G[:, :2] - [.29, -.10])).sum(-1))[:, None]; k = np.clip(np.sin(np.pi * np.clip(t + .8, 0, 9.8) / 10), .15, 1)
        def at(w, h): return np.c_[G[:, :2] + o * (np.asarray(w) * k)[:, None], h]
        foot, lo, mid, up, top = G[:, 2:].T; lip = lo + (mid - lo) * .46
        rows = [at(-.012, foot), at(.0005, lo), at(.0030, lo + .006), at(.0030, lip - .003), at(-.0005, lip - .001), at(-.0005, lip + .001), at(.0035, lip + .003), at(.0035, mid), at(-.0085, up), at(-.0300, top)]
        p.sheet('Plastic', np.stack(rows, 1), .0036, nu=1, nv=1, smooth=False, crease=26)
        # the grained field on the upper face
        c = slice(int(n * .34), int(n * .74)); a = rows[7] * .84 + rows[8] * .16; b = rows[8] * .86 + rows[9] * .14; up_ = np.c_[o * .0010, np.full(n, .0009)]; p.sheet('PlasticGrey', np.stack([a + up_, rows[8] + up_ * 1.5, b + up_], 1)[c], .0012, nu=1, nv=1, smooth=False, crease=30)
        # inner bracket to the bar, and its screw
        a = np.array((.206, -.292, 1.146)); b = along(.180)[0] + [0, -.012, 0]; p.tube('Frame', fillet(np.array([a + [.012, -.018, .002], a, b]), [0, .02, 0], 4, False), .0075, 10); p.at(b + [0, .012, 0], seat_on(1, .178)[1]); p.turned('Frame', [(.0112, -.009), (.0170, -.009), (.0178, -.007), (.0178, .007), (.0170, .009), (.0112, .009)], 24); p.at()
        p.bolt((.2240, -.3165, 1.150), unit((-.05, -1, .1)), .006, 'washer'); e, d = along(.412); p.at(e, seat_on(1, .404)[1]); p.turned('Plastic', [(.0165, -.004), (.0205, -.002), (.0205, .004), (.0190, .006), (.0165, .006)], 28); p.at()
    two(p, one)


def pod(p, side, t, half, mat='Plastic'):
    o, A = seat_on(side, t); p.at(o, A); out = fillet(np.array([(-.020, -.027), (.012, -.030), (.022, -.018), (.024, .012), (.016, .024), (-.010, .026), (-.022, .016)]), .006, 4); p.slab(mat, out, -half, half, .003, [circle(.0112, 20)], 32, k=2, step=.008)


def left_switch(p):
    pod(p, 1, .2330, .0165); b = 'ButtonGrey'
    # buttons look at the rider: local -x is backwards
    p.box(b, (-.0225, .012, .006), (.006, .016, .015), .002); p.box('ButtonRed', (-.0235, .010, -.0095), (.006, .012, .008), .0015); p.tube(b, [(-.017, .024, -.008), (-.020, .029, -.008)], .0055, 14); p.box(b, (-.0205, -.012, -.001), (.010, .008, .013), .002); p.box('ButtonRed', (-.012, -.0285, .004), (.014, .007, .016), .002); p.box(b, (.013, .0245, .009), (.012, .006, .010), .0015); p.box('Plastic', (0, -.002, -.0005), (.0475, .0012, .031), .0003)
    marks(p, [((-.0221, .0015, .007), 'E'), ((-.0221, .001, -.009), 'A')]); p.at()
    o, A = seat_on(1, .2050); p.at(o, A); p.turned('Frame', [(.0112, -.006), (.0165, -.006), (.0165, .006), (.0112, .006)], 20); p.tube('Plastic', [(-.012, .003, 0), (-.027, .004, 0)], .0085, 18); p.tube('Plastic', [(-.026, .004, 0), (-.0295, .0042, 0)], .0058, 16); p.at()


def marks(p, L):
    if mesh.FAR: return
    for (x, y, z), c in L:
        for dz in (-.0025, .0025): p.box('PrintWhite', (x, y, z + dz), (.0006, .0010, .0035), .0002)


def right_switch(p):
    pod(p, -1, .2220, .0125); p.box('ButtonGrey', (-.0225, .014, 0), (.006, .009, .013), .002); p.box('ButtonGrey', (-.015, .0255, 0), (.010, .005, .012), .0015); p.box('ButtonRed', (-.0235, -.009, 0), (.009, .022, .014), .003, M=np.array([[.97, -.24, 0], [.24, .97, 0], [0, 0, 1.]])); marks(p, [((-.0222, .005, 0), 'x')]); p.at()
    o, A = seat_on(-1, .2430); p.at(o, A); p.turned('Plastic', [(.0112, -.006), (.0225, -.006), (.0240, -.0045), (.0240, .0045), (.0225, .006), (.0112, .006)], 28)
    p.tube('Plastic', [(.010, .020, 0), (.012, .034, 0), (.012, .052, 0)], [.0055, .0055, .005], 12); p.at()


def brake_master(p):
    o, A = seat_on(-1, .190); p.at(o, A); p.turned('EngineBlack', [(.0112, -.011), (.0170, -.011), (.0180, -.009), (.0180, .009), (.0170, .011), (.0112, .011)], 26); p.box('EngineBlack', (.034, .006, -.004), (.026, .024, .034), .005, 2); p.at()
    c = np.array([-.163, -.270, 1.186]); d = along(.20)[1] * [-1, 1, 0]; K = np.stack([unit(d), unit(np.cross((0, 0, 1.), unit(d))), (0, 0, 1.)], -1); p.at(c, K); p.box('EngineBlack', (0, 0, 0), (.064, .044, .034), .004, 2); p.box('EngineBlack', (0, 0, .0195), (.068, .048, .006), .0025, 2)
    for x in (-.026, .026): p.bolt((x, .016 * np.sign(x), .0225), (0, 0, 1), .004, 'button')
    s = -1 if K[1, 1] < 0 else 1
    p.tube('Tank', [(.014, s * .020, -.004), (.014, s * .0232, -.004)], .0075, 18); p.tube('Zinc', [(.014, s * .0215, -.004), (.014, s * .0226, -.004)], .0092, 18)
    for i in range(4): p.box('EngineBlack', (0, -.012 + i * .007, .0228), (.040, .0014, .0008), .0003)
    p.at()


def clutch_perch(p):
    o, A = seat_on(1, .1850); p.at(o, A); p.turned('EngineBlack', [(.0112, -.009), (.0165, -.009), (.0165, .009), (.0112, .009)], 24); p.box('EngineBlack', (.030, .002, .010), (.030, .016, .032), .004, 2); p.tube('Zinc', [(.040, .002, -.004), (.041, .002, -.018)], .006, 12); p.tube('Rubber', [(.041, .002, -.016), (.042, .002, -.040)], .0068, 12)
    if not mesh.FAR:
        for i in range(5): p.tube('Rubber', [(.041, .002, -.018 - i * .0045), (.0411, .002, -.0200 - i * .0045)], .0080, 12)
    p.at()


LEVER_PIVOT = dict(front=np.array([-.2080, -.2500, 1.1500]), clutch=np.array([.2080, -.2500, 1.1500]))


def lever(p, side, clutch):
    """Forged hand lever: a flat bar with a ball at its end and an adjuster at its root."""
    o = LEVER_PIVOT['clutch' if clutch else 'front']; s = side; L = np.array([(0, 0, 0), (.022, .006, -.001), (.050, .013, -.003), (.095, .036, -.006), (.140, .059, -.010), (.168, .072, -.012)]) * [s, 1, 1] + o; X = spline(L, 6); n = len(X); t = np.linspace(0, 1, n)
    wid = np.interp(t, [0, .12, .3, .8, 1], [.0085, .0090, .0072, .0056, .0045]); S_ = []
    for i in range(n):
        d = unit(X[min(i + 1, n - 1)] - X[max(i - 1, 0)]); a = unit(np.cross((0, 0, 1.), d)); u = np.cross(d, a); r = mesh.ring_oval(1, 1, q(14, 8), 3); S_.append(X[i] + r[:, :1] * a * wid[i] + r[:, 1:] * u * wid[i] * .62)
    p.loft('CastSilver', S_); p.ball('CastSilver', X[-1], .0085, 18); p.at(o); p.turned('Zinc', [(0, -.0095), (.0055, -.0095), (.0055, .0095), (0, .0095)], 14); p.turned('CastSilver', [(.0055, -.0070), (.0105, -.0070), (.0105, .0070), (.0055, .0070)], 20); p.at()
    if clutch: p.tube('Zinc', [o + [-.004, -.014, 0], o + [.016, -.010, 0]], .0045, 10)
    else: p.at(o + [-.030, .000, .0], np.eye(3)); p.turned('Zinc', [(0, -.0065), (.008, -.0065), (.008, .0065), (0, .0065)], 16); p.at()


def cables(p):
    """Those that end at the steering head go with the bars; the way on belongs to the frame."""
    e = PIVOT + [0, .010, .02]
    for a, b, r, m in (((.176, -.244, 1.146), (.060, -.300, 1.000), .0036, 'Cable'), ((-.185, -.238, 1.118), (-.050, -.300, .985), .0042, 'Cable'), ((.203, -.223, 1.138), (.045, -.292, .980), .0040, 'Cable'), ((-.225, -.231, 1.200), (-.060, -.305, 1.005), .0036, 'Cable'), ((-.215, -.234, 1.196), (-.070, -.300, 1.000), .0036, 'Cable')):
        a, b = np.array(a), np.array(b); s = np.sign(a[0]); m1 = a + [-s * .030, -.030, -.006]; m2 = (a + b) / 2 + [s * .004, -.050, -.006]; p.tube(m, spline([a, m1, m2, b], 9), r, 8)
    for s, x, y, z, r in ((1, .172, -.246, 1.140, .0042), (1, .150, -.250, 1.128, .0034), (-1, .160, -.246, 1.136, .0042), (-1, .178, -.250, 1.150, .0036), (-1, .140, -.254, 1.120, .0032)): p.tube('Cable', spline([(s * x, y, z), (s * (x - .012), y - .070, z - .006), (s * (x - .045), y - .088, z - .070), (s * (x - .085), -.312, .985)], 9), r, 8)
    # brake pipe from the pump down the right leg, bound to the lower clamp
    a = to_world((-LEG + .032, LEAD - .010, -.176)); p.tube('Cable', spline([(-.140, -.278, 1.160), (-.112, -.345, 1.090), (-.074, -.372, .990), a + [0, -.018, .060], a], 9), .0038, 8)


# --- lower fork -----------------------------------------------------------------------------------------------------
def lower(p):
    def leg():
        p.at(to_world((LEG, LEAD, 0)), M)
        p.turned('Chrome', [(0, -.560), (.0205, -.560), (.0205, -.200), (0, -.200)], 40)
        p.turned('EngineBlack', [(.0207, -.5400), (.0235, -.5400), (.0250, -.5430), (.0250, -.5900), (.0258, -.6100), (.0262, -.6500), (.0240, -.6650), (0, -.6700)][::-1], 36, 35)
        ax = LEAD * 0 - .031                                                                           # the axle lies before the leg
        out = np.array([(.024, -.585), (.026, -.660), (.010, -.690), (ax + .006, -.690), (ax - .024, -.676), (ax - .026, -.640), (ax - .012, -.622), (-.024, -.585)]); k = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); p.at(p.o, M @ k)
        p.slab('EngineBlack', fillet(out, .008, 3), -.018, .020, .003, [], 32, k=2); p.at(to_world((LEG, LEAD + ax, TA)), M @ k); p.turned('EngineBlack', [(.0225, -.022), (.0225, .023), (.0200, .025), (.0125, .025)], 30)
        p.turned('Zinc', [(.0125, .0240), (.0125, .0265), (.0110, .0275), (.0070, .0275), (.0070, .0200), (0, .0200)], 24)
        # fork lug behind for the caliper: two arms with a triangle between
        p.at(to_world((LEG - .010, LEAD, 0)), M @ k); T = np.array([(.018, -.560), (.090, -.545), (.112, -.560), (.112, -.578), (.086, -.600), (.070, -.655), (.060, -.668), (.018, -.655)]); p.slab('EngineBlack', fillet(T, .005, 3), -.007, .007, .0015, [fillet(np.array([(.030, -.572), (.078, -.561), (.066, -.612), (.030, -.612)]), .005), fillet(np.array([(.030, -.622), (.063, -.622), (.056, -.646), (.030, -.642)]), .004)], 30)
        for y, z in ((.099, -.569), (.066, -.655)): p.bolt((y, z, .0045), (0, 0, 1), .008, 'flange')
        caliper(p); p.at()
    two(p, leg)
    p.at((0, FRONT['y'], FRONT['R']), np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])); p.turned('Zinc', [(0, -.085), (.0105, -.085), (.0105, .085), (0, .085)], 20)
    for s in (1, -1): p.turned('EngineBlack', [(.0106, .0755), (.0175, .0755), (.0175, .0785), (.0106, .0785)] if s > 0 else [(.0106, -.0785), (.0175, -.0785), (.0175, -.0755), (.0106, -.0755)], 24)
    p.at(); fender(p); lines(p)


def caliper(p):
    """Two pistons, black, a bright rib on the outside. In the axes of the leg (back, up, out)."""
    c = np.array([.1010, -.6180]); a = 14 * ANG; k = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); o = np.array([(-.022, -.046), (.014, -.047), (.0245, -.030), (.0245, .026), (.013, .044), (-.020, .044), (-.026, .010), (-.026, -.020)]); O = fillet(o @ k.T + c, .006, 3)
    x = .0665 - LEG + .010                                                                             # the disc, seen from here
    p.slab('EngineBlack', O, x + .004, x + .034, .004, [], 34, k=2, step=.012); p.slab('EngineBlack', O, x - .024, x - .004, .003, [], 34, k=1); p.slab('EngineBlack', fillet(np.array([(.0150, -.040), (.0245, -.028), (.0245, .024), (.0150, .040)]) @ k.T + c, .003), x - .006, x + .006, .001)
    t = np.linspace(-1, 1, 9); rib = np.stack([-.012 + .006 * t * t, .036 * t, np.full(9, x + .0345)], -1); rib = np.c_[rib[:, :2] @ k.T + c, rib[:, 2]]; p.tube('CastSilver', rib, np.r_[.0008, np.full(7, .0018), .0008], 8)
    for s in (-1, 1): q_ = np.array([.006, .020 * s]) @ k.T + c; p.tube('EngineBlack', [(*q_, x + .030), (*q_, x + .0375)], .0125, 22)
    for s in (-1, 1): q_ = np.array([-.026, .024 * s]) @ k.T + c; p.tube('Zinc', [(*q_, x - .020), (*q_, x - .0042)], .0050, 12); p.tube('Zinc', [(*q_, x + .0042), (*q_, x + .030)], .0050, 12)
    for s in (-1, 1): q_ = np.array([.0245, .008 + .010 * s]) @ k.T + c; p.tube('Zinc', [(*q_, x + .008), (*q_, x + .020)], .0035, 8)
    q_ = np.array([.008, .038]) @ k.T + c; p.tube('Zinc', [(*q_, x + .018), (*(q_ + [.004, .012]), x + .018)], .0055, 10); p.tube('Rubber', [(*(q_ + [.004, .012]), x + .018), (*(q_ + [.006, .020]), x + .018)], .0042, 10)
    for s in (-1, 1): [p.box('Steel', (*(np.array([-.024, .022 * s]) @ k.T + c), x + e * .0062), (.014, .034, .0052), .001) for e in (-1, 1)]


def fender(p):
    # beak over the wheel: rows across, from its back to its tip
    A = np.array([0, FRONT['y'], FRONT['R']]); rows = []
    for (px, top, edge), w, dip in zip(((1364, 562.5, 590), (1385, 561, 594), (1412, 561, 600), (1441, 563, 611.5), (1466, 566, 604), (1492, 571, 594), (1510, 575, 585), (1520, 579, 581)), (.116, .116, .112, .102, .082, .056, .032, .012), (.012, .012, .011, .009, .006, .003, .001, .0)):
        y, z = RP([(px, top + 3.5)], .06)[0]; e = RP([(px, edge)], w)[0]; h = z - e[1]; row = [(w, e[0], e[1]), (w * .97, e[0], e[1] + h * .45), (w * .70, y, z), (w * .60, y, z - dip * .15), (w * .34, y - .002, z - dip)]; rows.append(row + [(0, y - .002, z - dip * 1.05)] + [(-a, b, c) for a, b, c in row[::-1]])
    p.sheet('Plastic', np.stack([spline(np.array(rows)[::-1][:, j], 3) for j in range(11)], 1), .0035, nu=1, nv=2, smooth=False, crease=20)
    def leg():
        out = RP([(1366, 586), (1433, 605), (1442.5, 612), (1449, 639), (1480, 727), (1474, 745), (1459.5, 756), (1444, 751), (1416, 694), (1380, 623), (1364, 600)], .098); f = mesh.Plate([(*RP([(1366, 586)], .098)[0], .1150), (*RP([(1442, 612)], .098)[0], .1060), (*RP([(1460, 755)], .098)[0], .1220), (*RP([(1416, 694)], .098)[0], .1270), (*RP([(1475, 735)], .098)[0], .1150), (*RP([(1400, 640)], .098)[0], .1250)])
        p.panel('PlasticGrey', out, f, 1, .004, .002, .012); e = RP([(1414, 601), (1431, 605), (1441, 612), (1448, 639), (1463, 684), (1478, 727)], .105); x = f(e) - .002; p.sheet('PlasticGrey', [[(x[i], *e[i]), (x[i] - .010, e[i][0] - .006, e[i][1] - .001), (x[i] - .030, e[i][0] - .003, e[i][1])] for i in range(6)], .003, nu=3, nv=2, smooth=False, crease=24)
        for x, z in ((1415.5, 658), (1442.5, 708)): y, h = RP([(x, z)], .12)[0]; p.bolt((f(np.array([[y, h]]))[0] - .001, y, h), (1, 0, 0), .006, 'washer', 'EngineBlack')
        k = RP([(1438, 712)], .11)[0]; p.box('EngineBlack', (.112, k[0] + .006, k[1]), (.010, .020, .050), .003); g = to_world((LEG, LEAD, -.548)); p.tube('EngineBlack', [g, (.112, k[0] + .010, k[1] - .010)], .0075, 12)
    two(p, leg)
    # sheet behind the wheel, close to the tyre
    t = np.linspace(97, 172, 13) * ANG; rows = []
    for i, a in enumerate(t):
        r = .3480 + .004 * i / 12; w = np.interp(i, [0, 3, 9, 11, 12], [.074, .072, .062, .046, .030]); lift = .0; b = np.pi - a
        c = np.array([A[1] + r * np.sin(a - np.pi / 2) * 1., A[2] + r * np.cos(a - np.pi / 2)]); u = (c - A[1:]) / r; row = []
        for s, d in ((-1, -.030), (-.93, -.006), (-.55, .004), (0, .007), (.55, .004), (.93, -.006), (1, -.030)): row.append((s * w, *(A[1:] + u * (r + d))))
        rows.append(row)
    p.sheet('Plastic', np.array(rows), .003, nu=3, nv=3)
    def stay():
        a, b, c, d = RP([(1296, 668), (1316, 672), (1345, 716), (1327, 724)], .085); S_ = np.array([a, b, c, d]); p.at((0, 0, 0), np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])); p.slab('Plastic', fillet(S_, .004), .052, .090, .003, [], 30, k=2)
        e = RP([(1343, 724)], .115)[0]; p.at((0, *e), np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])); p.turned('ReflectorAmber', [(.0265, .1130), (.0265, .1170), (.0250, .1185), (0, .1188)], 40); p.turned('EngineBlack', [(0, .1090), (.0280, .1090), (.0280, .1160), (.0268, .1165), (.0266, .1130)], 40); p.turned('EngineBlack', [(.008, .088), (.008, .110)], 12); p.at()
        p.at((0, 0, 0)); h = RP([(1360, 737)], .11)[0]; p.box('EngineBlack', (.083, h[0] + .010, h[1] + .010), (.012, .044, .044), .004); p.bolt((.0885, *h), (1, 0, 0), .008, 'flange')
    two(p, stay)


def lines(p):
    """Brake pipes over the wheel to both calipers, and the wheel sensor's lead."""
    a = to_world((-LEG + .036, LEAD + .034, -.450)); c = to_world((.0845, LEAD + .0985, -.556)); d = c * [-1, 1, 1]; m = to_world((0, .075, -.330))
    p.tube('Cable', spline([a + [0, 0, .010], a + [-.010, .030, -.040], (-.086, d[1] + .012, d[2] + .080), d + [.0, .008, .022], d], 9), .0036, 8); p.tube('Cable', spline([d + [.002, .012, .030], (-.082, d[1] + .010, d[2] + .110), (-.055, -.4330, .640), (0, -.4250, .655), (.055, -.4330, .640), (.082, c[1] + .010, c[2] + .110), c + [0, .008, .026], c], 9), .0036, 8)
    p.tube('Cable', spline([to_world((.075, -.050, -.625)), to_world((.082, .020, -.600)), to_world((.080, .070, -.540)), to_world((.070, .085, -.440)), to_world((.050, .070, -.380))], 8), .0022, 6)
