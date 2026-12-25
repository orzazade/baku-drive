"""Bahram Gur and the dragon: sculpted by eye after four photographs, sizes from the side view and the front view. Local axes of the kit: x to the right as seen from the square, y towards the square, z up, in metres.
0 is the paving. He stands astride the coiled dragon, holds its jaw with his left hand and swings the sword behind his head with his right."""
import numpy as np
from math import sin, cos, pi, tau
import mason as m, clothes as k
from figure import Clay, limb, bend, block, egg, head, hand, turn, lay
BRONZE, FINE = np.array([.300, .302, .280]), 1.
V = lambda *p: np.array(p, float); unit = lambda v: v/np.linalg.norm(v)
# joints
HIPS = V(-.15, .05, 2.40); HL, HR = V(.07, .13, 2.34), V(-.37, -.02, 2.34); KL, KR = V(.37, .68, 1.62), V(-.50, -.56, 1.56); AL, AR = V(.70, .84, .84), V(-.56, -1.12, .72)
NECK = V(.02, .10, 3.62); SL, SR = V(.46, .24, 3.36), V(-.47, -.08, 3.58); EL, ER = V(.65, .74, 2.78), V(-.42, -.24, 4.34); WL, WR = V(.29, .98, 2.27), V(-.33, -.70, 3.98)
# the dragon's body: middle and radius
COIL = [(.70, -.10, .50, .10), (.62, -.62, .60, .20), (.06, -.90, .66, .27), (-.52, -.72, .66, .29), (-.78, -.12, .62, .28), (-.52, .42, .58, .26), (.02, .60, .56, .22), (.45, .42, .50, .10)]          # an inner coil on the mound
PATH = [(1.13, -.66, .37, .205), (1.14, -.30, .40, .27), (1.08, .08, .44, .31), (.78, .72, .50, .35), (.12, 1.10, .52, .36), (-.52, 1.12, .62, .345), (-.90, .92, .96, .335), (-.84, .86, 1.30, .305), (-.56, .92, 1.54, .28), (-.26, 1.00, 1.74, .265)]
TAIL = [(1.13, -.22, .40, .200), (1.11, -.72, .36, .222), (.84, -1.14, .34, .225), (.20, -1.38, .33, .21), (-.52, -1.32, .33, .19), (-1.06, -.84, .32, .165), (-1.28, -.14, .28, .135), (-1.30, .50, .22, .10), (-1.12, 1.02, .16, .065), (-.84, 1.34, .16, .030)]


def spline(P, step):
    P = np.asarray(P, float); Q = np.concatenate([[2*P[0] - P[1]], P, [2*P[-1] - P[-2]]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, 30, endpoint=False): out.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t**2 + (3*b - 3*c + d - a)*t**3))
    out = np.array(out + [P[-1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out[:, :3], axis=0), axis=1))]); n = max(4, round(s[-1]/step)); return np.stack([np.interp(np.linspace(0, s[-1], n + 1), s, out[:, j]) for j in range(P.shape[1])], 1), s[-1]


def frames(P, first):
    """At every point the way along, and two ways across that turn as little as possible."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = [unit(first - (first@T[0])*T[0])]
    for t in T[1:]: A.append(unit(A[-1] - (A[-1]@t)*t))
    A = np.array(A); return T, A, np.cross(T, A)


def scaled(path, first, k_=30, step=.05, tile=.62, flip=False, start=0.):
    """A round body with scales. Each has its corners once round, plus a seam below for the picture. Returns points on its skin: at(share of the length, angle) -> (place, outwards, along)."""
    Q, long = spline(path, step); P, R = Q[:, :3], Q[:, 3]; T, A, B = frames(P, first); n = len(P); w = np.linspace(0, tau, k_ + 1); wave = 1 + .018*np.sin(np.linspace(0, long*9, n))[:, None]
    N = A[:, None]*np.cos(w)[None, :, None] + B[:, None]*np.sin(w)[None, :, None]; X = P[:, None] + N*(R[:, None]*wave)[..., None]; dr = np.gradient(R)/(long/(n - 1)); M = N - T[:, None]*dr[:, None, None]; M /= np.linalg.norm(M, axis=2)[..., None]
    turns = max(1, round(tau*np.median(R)/tile)); uv = np.stack(np.broadcast_arrays(w[None]/tau*turns, (start + np.linspace(0, long, n)*(1 if flip else -1))[:, None]/tile), 2); F = m.grid_faces(k_ + 1, n); m.put('HeroScale', X.reshape(-1, 3), M.reshape(-1, 3), F if np.cross(X[0, 1] - X[0, 0], X[1, 0] - X[0, 0])@N[0, 0] > 0 else F[:, ::-1], uv.reshape(-1, 2), BRONZE)
    for e, i in ((-1, 0), (1, n - 1)): c = X[i, :-1]; f = [[0, j, j + 1] for j in range(1, k_ - 1)]; q = np.array(f); g = np.cross(c[1] - c[0], c[2] - c[0])@T[i]*e; m.put('HeroBronze', c, np.tile(T[i]*e, (k_, 1)), q if g > 0 else q[:, ::-1], c[:, :2], BRONZE*.7)
    def at(s, a): j = int(round(np.clip(s, 0, 1)*(n - 1))); q = A[j]*cos(a) + B[j]*sin(a); return P[j] + q*R[j], q, T[j], R[j]
    at.long = long; return at


def stud(p, q, r, high):
    """A round boss with a ring, on a skin at p that looks to q."""
    a = unit(np.cross(q, V(.31, .2, .93))); b = np.cross(q, a); prof = [(1.0, -.25), (1.0, .10), (.86, .34), (.70, .22), (.60, .30), (.42, .82), (.18, 1.0)]; n = 12; w = np.arange(n + 1)*tau/n; X = np.array([[p + (a*cos(t) + b*sin(t))*r*u + q*high*h for t in w] for u, h in prof]); G = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0)); G /= np.maximum(np.linalg.norm(G, axis=2), 1e-9)[..., None]; s = 1 if G[4].mean(0)@q + G[5].mean(0)@q > 0 else -1
    F = m.grid_faces(n + 1, len(prof)); F = F if s > 0 else F[:, ::-1]; m.put('HeroBronze', X.reshape(-1, 3), (G*s).reshape(-1, 3), F, np.stack([X[..., 0] + X[..., 1], X[..., 2]], 2).reshape(-1, 2)/1.6, BRONZE*1.1); c = np.concatenate([X[-1, :-1], [p + q*high*1.04]]); f = np.array([[j, (j + 1) % n, n] for j in range(n)]); m.put('HeroBronze', c, np.tile(q, (n + 1, 1)), f if np.cross(c[1] - c[0], c[n] - c[0])@q > 0 else f[:, ::-1], c[:, :2]/1.6, BRONZE*1.1)


def fin(p, q, t, high, long):
    """A pointed plate on the ridge that leans back."""
    s = np.cross(q, t); w = .045; base = [p - q*.05 - t*long*.5 + s*w*.4, p - q*.05 + t*long*.5 + s*w, p - q*.05 + t*long*.5 - s*w, p - q*.05 - t*long*.5 - s*w*.4]; top = p + q*high + t*long*.42; X = [*base, top]
    for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 1, 2, 3)):
        c = np.array([X[i] for i in f]); g = unit(np.cross(c[1] - c[0], c[2] - c[0])); mid = np.mean(X, 0); c = c if g@(c.mean(0) - mid) > 0 else c[::-1]; g = g if g@(c.mean(0) - mid) > 0 else -g; m.put('HeroBronze', c, np.tile(g, (len(c), 1)), [[0, i, i + 1] for i in range(1, len(c) - 1)], c[:, [0, 2]]/1.6, BRONZE*.95)


def man():
    b = Clay((-1.05, -1.75, .45), (1.15, 1.55, 4.75), .0185/FINE); A = b.add
    limb_, egg_ = limb, egg; W = 1.15      # he is broad: all that is flesh is thicker by this much
    def L(a, b, ra, rb=None, *q, **o): return limb_(a, b, ra*W, None if rb is None else rb*W, *q, **o)
    def O(c, q, *o): return egg_(c, np.asarray(q)*W, *o)
    # legs: thigh with its long muscles, knee cap, shin and calf, ankle
    for h, kn, an, out, i in ((HL, KL, AL, V(.55, .84, 0), 0), (HR, KR, AR, V(-.30, .95, 0), 1)):
        d, e = unit(kn - h), unit(an - kn); f = unit(V(0, 1, .15) - (V(0, 1, .15)@d)*d) if i else unit(V(.1, .3, 1) - (V(.1, .3, 1)@d)*d); s = np.cross(d, f); c = unit(-e*.2 + f)
        A(L(h - d*.04, kn, .225, .138), .10); A(L(h + d*.12 + f*.075, kn - d*.12 + f*.045, .125, .085), .06); A(L(h + d*.2 + s*.09 + f*.03, kn - d*.10 + s*.055, .105, .070), .05); A(L(h + d*.2 - s*.09 + f*.02, kn - d*.06 - s*.060, .105, .080), .05); A(L(h + d*.10 - f*.10, kn - d*.10 - f*.055, .125, .075), .05)
        A(O(kn + c*.085, (.085, .075, .10)), .05); A(L(kn, an, .128, .080), .05); g = unit(f - (f@e)*e) if i else unit(V(0, 1, .2) - (V(0, 1, .2)@e)*e); A(L(kn + e*.12 - g*.075, kn + e*.52 - g*.045, .105, .065), .06); A(L(kn + e*.14 + np.cross(e, g)*.055 - g*.04, kn + e*.46 + np.cross(e, g)*.03, .080, .050), .05); A(L(kn + e*.08 + g*.075, an + g*.035, .045, .040), .05)
        for q in (1, -1): A(O(an + s*q*.065 + V(0, 0, .02), .045), .03)
        t = unit(out); r = np.cross(t, V(0, 0, 1)); A(L(an - t*.08 - V(0, 0, .09), an + t*.10 - V(0, 0, .06), .095, .100), .05); A(L(an + t*.05 - V(0, 0, .04), an + t*.36 - V(0, 0, .135), .090, .062), .06); A(L(an + t*.32 + r*.06 - V(0, 0, .15), an + t*.32 - r*.06 - V(0, 0, .15), .050), .04)
        for j in range(5): x = (j - 2)*.044*(1 if i else -1); A(L(an + t*(.36 - abs(x)*.3) + r*x - V(0, 0, .148), an + t*(.465 - abs(x + .04)*.6) + r*x*1.12 - V(0, 0, .160), .031, .026), .010)
    # trunk: its own axes a (to his left), f (forwards), u (up); the shoulders are turned against the hips
    u = unit(NECK - HIPS); a = SL - SR; a = unit(a - (a@u)*u); f = np.cross(u, a); f = f if f[1] > 0 else -f; R = np.stack([a, f, u], 1); C = HIPS + u*.86; T = lambda x, y, z: C + a*x*1.12 + f*y*1.14 + u*z; h = unit(HL - HR); H = np.stack([h, unit(np.cross(V(0, 0, 1), h)), V(0, 0, 1)], 1)
    A(O(HIPS + V(0, .0, .02), (.335, .255, .25), H), .10); A(L(HIPS + u*.10, HIPS + u*.60, .255, .285), .12); A(O(T(0, -.02, -.02), (.385, .285, .46), R), .12); A(O(T(0, -.04, .22), (.40, .215, .20), R), .10)
    for e in (-1, 1):
        A(O(T(e*.170, .180, .150), (.205, .080, .130), R@turn(0, 0, -e*.30)), .030)                              # breast
        for z, w in ((-.13, .085), (-.27, .085), (-.41, .085), (-.56, .095)): A(O(T(e*.078, .235 - .02*abs(z + .3), z), (.080, .050, .062), R), .014)           # belly
        for i in range(5): A(O(T(e*(.275 - .012*i), .125 - .010*i, -.02 - .085*i), (.075, .085, .036), R@turn(0, 0, e*.45)), .014)                              # ribs
        A(L(T(e*.30, -.10, .12), T(e*.20, -.08, -.42), .125, .080), .08); A(L(T(e*.26, .06, -.40), T(e*.27, .05, -.62), .085, .10), .06)                     # sides
        A(L(T(e*.07, -.235, .26), T(e*.075, -.215, -.72), .070, .075), .03); A(O(T(e*.19, -.225, .10), (.125, .070, .17), R@turn(0, 0, e*.3)), .05); A(L(T(e*.06, -.12, .44), T(e*.34, -.06, .28), .110, .085), .07); A(O(HIPS + H@V(e*.155, -.18, -.10), (.185, .165, .20)), .08)                     # back, blades, neck to shoulder, seat
        A(L(T(0, .13, .30), T(e*.33, .06, .30), .035, .040), .03)                                             # collar bone
    A(L(T(0, -.05, .28), NECK + V(.04, .10, .14), .165, .145), .08)
    for e in (-1, 1): A(L(T(e*.05, .11, .31), NECK + V(.04 + e*.13, .02, .16), .036, .042), .03)
    # arms
    for s, l, w, up, i in ((SL, EL, WL, V(.35, .6, .7), 0), (SR, ER, WR, V(-.5, .8, .2), 1)):
        d, e = unit(l - s), unit(w - l); g = unit(up - (up@d)*d); A(O(s + d*.05, (.150, .150, .165)), .10); A(L(s + d*.16, T((.30, -.30)[i], .02, .02), .085, .13), .10); A(L(s, l, .140, .108), .06); A(L(s + d*.22 + g*.050, l - d*.10 + g*.030, .092, .068), .04); A(L(s + d*.12 - g*.065, l - d*.12 - g*.040, .092, .066), .04); A(O(l - d*.0, (.108, .108, .108)), .05)
        q = unit(np.cross(d, e)); A(L(l, w, .112, .070), .05); A(L(l + e*.02 + q*.040, l + e*.32 + q*.012, .078, .050), .04); A(L(l + e*.02 - q*.045, l + e*.30 - q*.015, .074, .050), .04); A(O(l - e*.02 - g*.06, .058), .04)
    # cloth round the hips: a short wrapped skirt, a twisted belt, a knot at his left front with two ends
    cx, cy = HIPS[0] + .01, HIPS[1] + .05; A(k.drape([(2.05, cx, cy + .02, .440, .455), (2.18, cx, cy + .015, .442, .430), (2.36, cx, cy, .430, .385), (2.56, cx, cy - .01, .405, .335), (2.72, cx + .02, cy, .370, .310)], ((9, .040, .010, .9), (5, .030, .008, .6)), rim=.012, hem=.05, seed=6), .015)
    for z, rr, sh in ((2.64, .066, 0.), (2.71, .058, 1.1), (2.57, .050, 2.2)):
        Q = [V(cx + .01 + .405*cos(t), cy + .335*sin(t), z + .040*sin(t + .6) + .014*sin(3*t + sh)) for t in np.linspace(0, tau, 19)]
        for g in bend(Q, rr): A(g, .010)
    kn = V(cx + .16, cy + .385, 2.66); A(egg_(kn, (.115, .085, .095)), .015); A(egg_(kn + V(.10, .0, .04), (.080, .060, .055)), .012); A(egg_(kn + V(-.095, .015, -.02), (.080, .060, .055)), .012)
    for x, l in ((.02, .34), (.12, .26)): A(limb_(kn + V(x, .02, -.05), kn + V(x*1.6, .10, -l), .050, .072, .016, 3., seed=int(x*100) + 9, flat=.6), .012)
    skins = [b.skin(int(62000*FINE))]
    g = Clay((-.62, -1.05, 1.95), (.75, 1.45, 4.35), .0125/FINE); hand(g, WL + unit(WL - EL)*-.02, V(-.35, .38, -.45), V(-.70, .10, .55), .40, .75, .10, 1, .02); d = unit(WR - ER); hand(g, WR - d*.02, V(.12, -.62, -.55), V(.35, .55, -.70), .40, 1.25, .02, -1, .02); g.add(limb(WL - unit(WL - EL)*.10, WL, .082, .076), .02); g.add(limb(WR - d*.10, WR, .080, .074), .02); skins.append(g.skin(int(15000*FINE)))
    c = Clay((-.42, -.42, 3.42), (.62, .80, 4.42), .0098/FINE); head(NECK + V(.05, .10, .10), .475, c, look=(-.10, -.40, .06), hair=cap, moustache=.8, brow=1.35); skins.append(c.skin(int(20000*FINE))); return skins


def cap(at_, k_, s, R):
    """A cloth wound tightly round the head, its end hangs down behind."""
    k_.add(egg(at_(0, -.06, .74), np.array([.365, .435, .300])*s, R), .02*s)
    for i, z in enumerate((.66, .75, .85)): q = (.372, .378, .335)[i]; pts = [at_(q*sin(t), -.06 + q*1.18*cos(t), z + .060*sin(t + i*2.1)) for t in np.linspace(0, tau, 15)]; [k_.add(g, .010*s) for g in bend(pts, .058*s)]
    [k_.add(g, .02*s) for g in bend([at_(.10, -.46, .70), at_(.16, -.56, .45), at_(.13, -.55, .12)], [.06*s, .085*s, .07*s])]


def beast():
    """Its head: jaws wide open to the sky, crooked teeth, nose curled up, ears, horns, fins at the cheeks."""
    N = V(-.24, .98, 1.92); b = Clay((-1.05, .52, 1.45), (.62, 1.58, 3.02), .0125/FINE); A = b.add; P = lambda *q: V(*q)
    A(limb(N - V(-.10, .05, .10), P(-.10, 1.02, 2.10), .238, .235), .06); A(egg(P(-.02, 1.00, 2.16), (.235, .235, .22)), .06)
    for g in bend([P(-.02, 1.02, 2.20), P(.03, 1.08, 2.46), P(.03, 1.14, 2.66), P(-.02, 1.18, 2.78)], [.205, .165, .135, .095]): A(g, .05)          # upper jaw
    A(egg(P(-.05, 1.20, 2.83), (.105, .100, .075)), .03); A(egg(P(.05, 1.24, 2.76), .060), .03)
    for g in bend([P(-.20, 1.02, 2.06), P(-.42, 1.08, 2.18), P(-.60, 1.14, 2.38), P(-.68, 1.16, 2.52)], [.165, .130, .105, .080]): A(g, .05)          # lower jaw
    A(egg(P(-.72, 1.17, 2.58), (.105, .095, .070)), .03); b.cut(limb(P(-.17, 1.10, 2.26), P(-.40, 1.20, 2.74), .070, .170), .03); b.cut(limb(P(-.17, 1.28, 2.24), P(-.34, 1.34, 2.60), .055, .120), .03); A(limb(P(-.20, 1.07, 2.22), P(-.40, 1.12, 2.50), .050, .026), .02)      # mouth and tongue
    for s in (-1, 1):
        for i in range(6): t = i/5; A(limb(P(-.115 + .03*t, 1.09 + s*.095 + .05*t, 2.36 + .36*t), P(-.215 + .03*t, 1.10 + s*.080 + .05*t, 2.385 + .37*t), .034, .009), .010); A(limb(P(-.265 - .30*t, 1.07 + s*.075 + .05*t, 2.215 + .26*t), P(-.220 - .28*t, 1.08 + s*.070 + .05*t, 2.315 + .27*t), .032, .009), .010)
        A(egg(P(.145, 1.05 + s*.145, 2.40), (.055, .070, .075)), .025); A(egg(P(.165, 1.06 + s*.175, 2.385), .036), .008); A(limb(P(.10, 1.04 + s*.12, 2.46), P(.20, 1.02 + s*.19, 2.40), .036, .024), .02)       # eyes under heavy brows
        for g in bend([P(.12, .98 + s*.13, 2.22), P(.24, .92 + s*.24, 2.10), P(.28, .88 + s*.30, 1.90)], [.075, .070, .022]): A(g, .03)       # ears
        for g in bend([P(.13, .96 + s*.10, 2.42), P(.27, .84 + s*.15, 2.52), P(.36, .72 + s*.17, 2.68)], [.055, .042, .014]): A(g, .02)       # horns
        for j in range(4): A(limb(P(-.30 - .07*j, 1.00 + s*.13, 2.06 + .05*j), P(-.36 - .11*j, .96 + s*.17, 1.84 + .06*j), .040, .016), .025)       # frill below the jaw
    for j in range(5): A(limb(P(.10 - .02*j, .82 + .02*j, 2.38 - .13*j), P(.24 - .03*j, .70 + .02*j, 2.40 - .15*j), .050, .012), .02)                 # crest
    v, f, n = b.skin(int(30000*FINE)); o = V(-.24, .98, 1.92); return [((v - o)*.88 + V(*PATH[-1][:3]), f, n)]


def sword():
    """A curved blade, wider before its tip; it hangs behind his back."""
    H_ = WR + V(.02, -.13, -.09); Q, _ = spline([(*(H_ + V(-.02, .10, .22)), .020), (*(H_ + V(0, 0, 0)), .055), (*(H_ + V(.03, .00, -.40)), .070), (*(H_ + V(.08, .09, -.84)), .088), (*(H_ + V(.14, .25, -1.22)), .098), (*(H_ + V(.18, .43, -1.50)), .012)], .05); P, W = Q[:, :3], Q[:, 3]; T, A, B = frames(P, V(0, 1, .2)); A = A
    prof = [(1, 0), (.35, .022), (-.85, .027), (-1, .0), (-.85, -.027), (.35, -.022)]; X = np.array([[P[i] + A[i]*W[i]*u + B[i]*h for u, h in prof] for i in range(len(P))]); n, c = X.shape[:2]
    for j in range(c):
        q = X[:, [j, (j + 1) % c]]; g = np.cross(q[1:, 0] - q[:-1, 0], q[:-1, 1] - q[:-1, 0]); g = np.concatenate([g, g[-1:]]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]; mid = (q[:, 0] + q[:, 1])/2 - P; s = 1 if (g*mid).sum(1).mean() > 0 else -1; F = m.grid_faces(2, n); o = np.cross(q[0, 1] - q[0, 0], q[1, 1] - q[0, 0])@(g[0]*s); m.put('HeroBronze', q.reshape(-1, 3), np.repeat(g*s, 2, 0), F if o > 0 else F[:, ::-1], q.reshape(-1, 3)[:, [1, 2]]/1.6, BRONZE*.95)
    for i, e in ((0, -1), (n - 1, 1)): f = np.array([[0, j, j + 1] for j in range(1, c - 1)]); g = np.cross(X[i, 1] - X[i, 0], X[i, 2] - X[i, 0])@T[i]*e; m.put('HeroBronze', X[i], np.tile(T[i]*e, (c, 1)), f if g > 0 else f[:, ::-1], X[i][:, :2], BRONZE*.8)
    b = Clay(H_ - .30, H_ + .34, .014); b.add(limb(H_ + V(-.02, .10, .22), H_ + V(0, .0, .0), .034, .036), .01); b.add(egg(H_ + V(-.025, .12, .26), .052), .01); b.add(limb(H_ + V(.0, -.17, -.04), H_ + V(.01, .13, -.07), .026, .026), .01); return [b.skin(1800)]


def rock():
    """What lies under the coils: lumps with scales pressed into them, down into the water."""
    b = Clay((-1.62, -1.75, -.30), (1.62, 1.75, .98), .030/FINE); r = np.random.default_rng(31); b.add(egg((-.02, -.05, .02), (1.36, 1.46, .50)), .05); b.add(egg((-.40, -.95, .20), (.55, .60, .42)), .15); b.add(egg((.62, .80, .22), (.50, .55, .50)), .12); b.add(egg((.10, -.05, .30), (.80, .80, .48)), .15)
    for i in range(34): a = r.uniform(0, tau); q = r.uniform(.35, 1.); s = r.uniform(.10, .24); b.add(egg((1.32*q*cos(a), 1.42*q*sin(a), .50*np.sqrt(max(0, 1 - .9*q*q)) - .02), (s*1.3, s, s*.6), turn(a)), .07)
    b.cut(block((0, 0, -.62), (3., 3., .40)), .01); return [b.skin(int(16000*FINE))]


def from_above(skins):
    for v, f, n in skins: m.put('HeroScale', v, n, f, np.stack([v[:, 0] + v[:, 2]*.4, v[:, 1] + v[:, 2]*.4], 1)/.66, BRONZE*.85)


def group():
    up = V(0, 0, 1.); body = scaled(PATH, V(1, 0, .2), step=.045); tail = scaled(TAIL, V(1, 0, .2), 24, step=.05, tile=.50, flip=True); scaled(COIL, V(1, 0, .2), 26, step=.05, tile=.56)
    def outwards(at, s):                              # the angle at which the skin looks up and out of the coil
        best = max(np.linspace(0, tau, 72, endpoint=False), key=lambda a: (lambda p, q, t, r: q@unit(V(p[0], p[1], 0)*.55 + up*.62))(*at(s, a))); return best
    for s in np.linspace(.16, .93, 13): p, q, t, r = body(s, outwards(body, s) - .55); stud(p - q*.012, q, .070, .055)
    for s in np.linspace(.05, .80, 13): p, q, t, r = tail(s, outwards(tail, s) - .5); stud(p - q*.010, q, r*.24, r*.18)
    for s in np.linspace(.42, .99, 11): p, q, t, r = body(s, outwards(body, s) + (.35 if s < .6 else .0)); fin(p, q, t, .11, .22)
    for s in np.linspace(.03, .93, 17): p, q, t, r = tail(s, outwards(tail, s) + .25); fin(p, q, -t*-1, r*.75, r*1.0)
    from_above(rock()); lay(man(), 0, 0, 0, 1., BRONZE, 'HeroBronze'); lay(beast(), 0, 0, 0, 1., BRONZE, 'HeroBronze'); lay(sword(), 0, 0, 0, 1., BRONZE*.95, 'HeroBronze')
