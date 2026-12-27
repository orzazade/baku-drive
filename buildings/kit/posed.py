"""Statues by pose, on the clay of figure.py: lofts along any line (legs, sleeves, robes, laps, horses), folds laid as strokes, a finer head and hand.
Built at the size of a person 1.80 m tall, x to the right as the viewer sees it, y TOWARDS the viewer, z up (as figure.py); `skins` turns it to the game's axes.

    b = Block((-.5, -.4, 0), (.5, .4, 1.9), .008)
    b.add(loft([((0, 0, .9), .17, .12), ((0, .02, 1.4), .20, .13)]), .03)      sections: middle, half width, half depth
    b.fold([(.1, .2, 1.3), (.05, .2, .6)], .03, .015)                          a fold: a line near the skin, laid onto it; half width, height (below 0: a groove)
    b.gather([...line at the top...], [...line at the hem...], 9, .03, .02)     nine folds from one line to the other

A fold is a stroke with a round back and one steep side: that is how thick cloth hangs, and what a sculptor models. It falls from what holds the cloth."""
import numpy as np
from math import sin, cos, pi, tau
from figure import Clay, limb, bend, block, egg, turn, thin, normals

FINE = 1.                                            # below 1: coarser clay, for trials


def V3(*p): return np.array(p, float)
def unit(v): v = np.asarray(v, float); return v/max(np.linalg.norm(v), 1e-9)


def spline(P, n=24):
    """A smooth line through the points, n spots equally far apart. Works on rows of any length."""
    P = np.asarray(P, float)
    if len(P) == 1: return np.repeat(P, n, 0)
    if len(P) == 2: return P[0] + (P[1] - P[0])*np.linspace(0, 1, n)[:, None]
    Q = np.concatenate([[2*P[0] - P[1]], P, [2*P[-1] - P[-2]]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; t = np.linspace(0, 1, 16, endpoint=False)[:, None]; m0, m1 = (c - a)/2, (d - b)/2; out.append(b*(1 + t*t*(2*t - 3)) + m0*(t*(1 - t)**2) + c*(t*t*(3 - 2*t)) + m1*(t*t*(t - 1)))
    out = np.concatenate(out + [Q[-2:-1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out[:, :3], axis=0), axis=1))]); u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, out[:, i]) for i in range(out.shape[1])], 1)


class Block(Clay):
    """Clay that looks closely only near the skin: about ten times faster on a big grid."""
    def __init__(s, lo, hi, step, core=(0., 0.)): super().__init__(lo, hi, step/FINE); s.core = np.array(core, float)      # core: x, y of an upright line in the middle; folds come from outside towards it

    def _part(s, shape, k):
        fn, lo, hi = shape; e = k + 3*s.step; a = [int(np.clip(np.floor((lo[i] - e - s.lo[i])/s.step), 0, s.n[i])) for i in range(3)]; b = [int(np.clip(np.ceil((hi[i] + e - s.lo[i])/s.step) + 1, 0, s.n[i])) for i in range(3)]
        q = tuple(slice(x, y) for x, y in zip(a, b)); ax = [s.ax[i][q[i]] for i in range(3)]; n = [len(x) for x in ax]
        if min(n) == 0: return q, np.zeros(n, np.float32)
        if min(n) < 9 or np.prod(n) < 60000: X, Y, Z = np.meshgrid(*ax, indexing='ij'); return q, fn(X.ravel(), Y.ravel(), Z.ravel()).reshape(n).astype(np.float32)
        m = 4; ci = [np.minimum(np.arange(0, (x - 2)//m + 2)*m, x - 1) for x in n]; X, Y, Z = np.meshgrid(*[x[c] for x, c in zip(ax, ci)], indexing='ij'); d = fn(X.ravel(), Y.ravel(), Z.ravel()).reshape(X.shape).astype(np.float32)
        for i in range(3): d = _between(d, ci[i], n[i], i)
        near = np.abs(d) < k + 7*s.step; I = np.nonzero(near); d[I] = fn(ax[0][I[0]], ax[1][I[1]], ax[2][I[2]]); return q, d

    def at(s, P):
        """Distance and way out of the skin at the points P."""
        g = (np.asarray(P, float) - s.lo)/s.step; i = np.clip(np.floor(g).astype(int), 1, s.n - 3); f = np.clip(g - i, 0, 1)
        def val(j):
            r = 0.
            for x in (0, 1):
                for y in (0, 1):
                    for z in (0, 1): r = r + s.f[np.clip(j[:, 0] + x, 0, s.n[0] - 1), np.clip(j[:, 1] + y, 0, s.n[1] - 1), np.clip(j[:, 2] + z, 0, s.n[2] - 1)]*np.where(x, f[:, 0], 1 - f[:, 0])*np.where(y, f[:, 1], 1 - f[:, 1])*np.where(z, f[:, 2], 1 - f[:, 2])
            return r
        E = np.eye(3, dtype=int); G = np.stack([val(i + E[k]) - val(i - E[k]) for k in range(3)], 1); return val(i), G/np.maximum(np.linalg.norm(G, axis=1), 1e-9)[:, None]

    def snap(s, P, times=12, out=0.):
        """The points moved onto the skin. out: they first step so far away from the core and come back until they meet the skin, so that they never land on the inner side of a cloth."""
        P = np.array(P, float)
        if out:
            r = P[:, :2] - s.core; r = np.column_stack([r/np.maximum(np.linalg.norm(r, axis=1), 1e-6)[:, None], np.zeros(len(P))]); g = np.linspace(out, -out, 36); D = np.stack([s.at(P + r*k)[0] for k in g]); hit = (D[1:] < 0) & (D[:-1] >= 0); j = hit.argmax(0); i = np.arange(len(P)); ok = hit.any(0); d0, d1 = D[j, i], D[j + 1, i]; k = g[j] + (g[j + 1] - g[j])*d0/np.maximum(d0 - d1, 1e-9)
            if ok.any(): k = np.interp(i, i[ok], k[ok]); q = np.pad(k, 4, mode='edge'); k = np.median(np.stack([q[a:a + len(k)] for a in range(9)]), 0); P = P + r*k[:, None]
        m = max(.03, 3*s.step)
        for _ in range(times): d, G = s.at(P); P -= G*np.clip(d, -m, m)[:, None]*.8
        return P

    def fold(s, P, w, h, skew=.35, ends=(.25, .15), snap=True, n=None, into=None, out=.09):
        """One fold along the line P. w: half width, h: height, each one number or two (start, end). skew: -1..1, how much steeper the left or right side is.
        ends: over which part of its length it comes up out of the cloth and dies again; 0 keeps it at full height to the very end."""
        P = np.asarray(P, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = n or int(np.clip(L/(.025), 6, 40)); P = spline(P, n)
        if snap:
            P = s.snap(P, out=out)
            for _ in range(3):
                for _ in range(5): P[1:-1] = (P[:-2] + 2*P[1:-1] + P[2:])/4      # a fold runs smooth over the smaller ones under it
                P = s.snap(P, 1)
        _, G = s.at(P); w0, w1 = np.broadcast_to(w, 2); h0, h1 = np.broadcast_to(h, 2); m = 2.6*max(w0, w1); a = np.clip(np.floor((P.min(0) - m - s.lo)/s.step).astype(int), 0, s.n); b = np.clip(np.ceil((P.max(0) + m - s.lo)/s.step).astype(int) + 1, 0, s.n)
        if (b <= a).any(): return s
        q = tuple(slice(x, y) for x, y in zip(a, b)); f = s.f[q]; I = np.nonzero(np.abs(f) < abs(max(h0, h1, key=abs)) + 3.5*s.step)
        if not len(I[0]): return s
        X = np.stack([s.ax[k][q[k]][I[k]] for k in range(3)], 1).astype(np.float32); A, D = P[:-1].astype(np.float32), np.diff(P, axis=0).astype(np.float32); LL = np.maximum((D*D).sum(1), 1e-10); best = np.full(len(X), 1e9, np.float32); T = np.zeros(len(X), np.float32); J = np.zeros(len(X), int)
        for j in range(len(A)):
            r = X - A[j]; t = np.clip(r@D[j]/LL[j], 0, 1); e = r - t[:, None]*D[j]; e = (e*e).sum(1); o = e < best; best[o] = e[o]; T[o] = t[o]; J[o] = j
        ok = best < m*m; X, T, J, best = X[ok], T[ok], J[ok], best[ok]; I = tuple(i[ok] for i in I); d = X - (A[J] + T[:, None]*D[J]); N = (G[J] + (G[J + 1] - G[J])*T[:, None]); S = np.cross(D[J]/np.sqrt(LL[J])[:, None], N); side = (d*S).sum(1); up = (d*N).sum(1)
        t = (J + T)/len(A); past = np.sqrt(np.maximum(best - side**2 - up**2, 0)); W = w0 + (w1 - w0)*t; H = h0 + (h1 - h0)*t; u = np.where(side > 0, side/(W*(1 - skew*.6)), side/(W*(1 + skew*.6)))
        e = np.ones(len(t))
        if ends[0] > 0: q_ = np.clip(t/ends[0], 0, 1); e *= q_*q_*(3 - 2*q_)
        if ends[1] > 0: q_ = np.clip((1 - t)/ends[1], 0, 1); e *= q_*q_*(3 - 2*q_)
        u = np.abs(u); prof = np.where(u < 2, (1 - np.minimum(u/2, 1)**2)**3, 0) if h0 + h1 > 0 else np.where(u < 1.6, (1 - np.minimum(u/1.6, 1)**1.3)**2, 0); d = (H*e*prof*np.exp(-(past/(W*.8))**2)).astype(np.float32)
        if into is None: f[I] -= d
        else: g = into[q]; g[I] = np.maximum(g[I], d)
        return s

    def gather(s, A, B, n, h, w=None, seed=0, wild=.3, mid=None, ends=(.25, .0), skew=.3, out=.09):
        """n folds from line A to line B, none quite like its neighbour; where two meet a sharp valley stays. mid: a line between, through which they pass. h: height at the start and the end.
        w: half width at both ends; without it they lie side by side. wild: how unlike they are."""
        r = np.random.default_rng(1000 + seed); L = lambda P: np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum(); w = np.broadcast_to(w, 2) if w is not None else np.maximum(np.array([L(A), L(B)])/n*.60, 1.3*s.step); A, B = spline(A, 60), spline(B, 60); M = spline(mid, 60) if mid is not None else None; h = np.broadcast_to(h, 2); D = np.zeros_like(s.f)
        for i in range(n):
            u = (i + .5 + (r.random() - .5)*wild*1.2)/n; v = (i + .5 + (r.random() - .5)*wild*1.4)/n; g = lambda L, u: L[int(np.clip(u, 0, 1)*59)]; a, b = g(A, u), g(B, v); a, b = a + (b - a)*r.random()*wild*.8, b - (b - a)*(r.random()*wild*.35 if ends[1] > 0 else 0); k = 1 + (r.random() - .5)*wild*2.6
            c = g(M, (u + v)/2) if M is not None else (a + b)/2 + (r.random(3) - .5)*wild*np.linalg.norm(b - a)*.10; s.fold([a, c, b], w*k**.5, h*k, skew*(1 if r.random() > .3 else -1), ends, into=D, out=out)
        s.f -= D; return s


def _between(d, c, n, ax):
    d = np.moveaxis(d, ax, 0); i = np.arange(n); j = np.clip(np.searchsorted(c, i, 'right') - 1, 0, len(c) - 2); t = ((i - c[j])/np.maximum(c[j + 1] - c[j], 1)).astype(np.float32).reshape(-1, *[1]*(d.ndim - 1)); return np.moveaxis(d[j]*(1 - t) + d[j + 1]*t, 0, ax)


def loft(rows, front=(0, 1, 0), n=2.3, shell=None, gap=None, pleats=(), caps=(True, True), spots=26, soft=.8):
    """A skin round any line. rows: (middle, half width, half depth[, way the front looks]). n: 2 round, 4 nearly a box. shell: hollow, so thick. gap(t) -> (from, to) in degrees, left open:
    0 looks to the viewer's right, 90 to the front. pleats: (how many round, height at the start, at the end, sway)."""
    C = np.array([r[0] for r in rows], float); FR = np.array([r[3] if len(r) > 3 else front for r in rows], float); R = spline(np.concatenate([C, [[r[1], r[2]] for r in rows], FR], 1), spots); C, ab, FR = R[:, :3], np.maximum(R[:, 3:5], .003), R[:, 5:]
    T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; Y = FR - (FR*T).sum(1)[:, None]*T; Y /= np.maximum(np.linalg.norm(Y, axis=1), 1e-9)[:, None]; Xa = np.cross(Y, T); Xa *= np.sign((Xa*np.where(np.abs(Xa).max(0) > 0, 1, 1)).sum(1)*0 + 1)[:, None]
    m = ab.max() + sum(max(p[1], p[2]) for p in pleats); A = C[:-1].astype(np.float32); D = np.diff(C, axis=0).astype(np.float32); LL = np.maximum((D*D).sum(1), 1e-10); f32 = lambda a: a.astype(np.float32)
    def fn(X, Y_, Z):
        sh = X.shape; P = np.stack([X.ravel(), Y_.ravel(), Z.ravel()], 1).astype(np.float32); out = np.empty(len(P), np.float32)
        for i in range(0, len(P), 200000): out[i:i + 200000] = one(P[i:i + 200000])
        return out.reshape(sh)
    def one(P):
        best = np.full(len(P), 1e9, np.float32); t = np.zeros(len(P), np.float32); J = np.zeros(len(P), np.int32)
        for j in range(len(A)):
            r = P - A[j]; q = np.clip(r@D[j]/LL[j], 0, 1); e = r - q[:, None]*D[j]; e = (e*e).sum(1); o = e < best; best[o] = e[o]; t[o] = q[o]; J[o] = j
        mix = lambda V: f32(V)[J] + (f32(V)[J + 1] - f32(V)[J])*(t[:, None] if V.ndim > 1 else t); c = mix(C); d = P - c; x, y, z = (d*mix(Xa)).sum(1), (d*mix(Y)).sum(1), (d*mix(T)).sum(1); q = mix(ab); u, v = np.abs(x/q[:, 0]), np.abs(y/q[:, 1]); r = np.maximum((u**n + v**n)**(1/n), 1e-5); l = np.sqrt(x*x + y*y); s = np.where(l > 1e-6, l*(1 - 1/r), -q.min(1)); w = np.arctan2(y/q[:, 1], x/q[:, 0]); k = (J + t)/len(A)
        for i, (many, h0, h1, sway) in enumerate(pleats): s = s - (h0 + (h1 - h0)*k)*((np.abs(np.cos(many*w/2 + sway*np.sin(k*4 + i*2) + 1.1*np.sin(w*2 + i)))**.7) - .6)*(.65 + .35*np.sin(w*3 + i*1.7))*1.6
        s = s*soft
        if shell: s = np.maximum(s, -(s + shell))
        e0, e1 = (C[0] - P)@f32(T[0]), (P - C[-1])@f32(T[-1]); s = np.where((J == 0) & (t <= 0), np.maximum(s, e0) if caps[0] else np.sqrt(np.maximum(s, 0)**2 + e0**2) + np.minimum(s, 0)*(e0 < 1e-5), s); s = np.where((J == len(A) - 1) & (t >= 1), np.maximum(s, e1), s)
        if gap: p0, p1 = [np.radians(np.asarray(a, np.float32)) for a in gap(k)]; h = (p1 - p0)/2; e = np.abs((w - (p0 + p1)/2 + pi) % tau - pi) - h; s = np.maximum(s, -e*l*.9)
        return s.astype(np.float32)
    return fn, C.min(0) - m, C.max(0) + m


def features(c, s, clay, look=(0., 0., 0.), cover=None, hair=None, beard=None, moustache=0., brow=1., nose=1., cheek=1., jaw=1., age=.5, ears=True, lips=1., neck=1., woman=False):
    """A head for a monument. c: the chin's height on the neck line; s: from chin to crown; look: turn(yaw, pitch, roll). cover(at, clay, s, R) comes before the face (a cloth, a hood),
    beard and hair after it. In head units: chin 0, mouth .22, nose .35, eyes .50, crown 1."""
    R = turn(*look); c = np.asarray(c, float); clay.core = (c + s*(R@V3(0, -.05, .5)))[:2]; at_ = lambda *p: c + s*(R@np.array(p, float)); f_ = .90 if woman else 1.
    def E(p, r, k=.05, cut=False): (clay.cut if cut else clay.add)(egg(at_(*p), np.array(r)*s, R), k*s)
    def L(p, q, a, b=None, k=.03, cut=False): (clay.cut if cut else clay.add)(limb(at_(*p), at_(*q), a*s, (a if b is None else b)*s), k*s)
    if cover: cover(at_, clay, s, R)
    clay.add(limb(at_(0, -.10, .26), at_(0, -.16, -.50), .185*s*neck*f_, .225*s*neck*f_), .06*s); E((0, -.08, .655), (.335, .42, .355)); E((0, .05, .46), (.272*f_, .315, .42), .08)
    E((0, .17, .135), (.155*jaw*f_, .165, .135), .10); E((0, .285, .055), (.080*jaw, .070, .062), .06)
    for e in (-1, 1): L((e*.190*jaw*f_**1.6, .0, .25), (e*.085*jaw*f_, .22, .075), .070, .062, .09); E((e*.175, .215, .375), (.085*cheek*f_, .095, .070), .07)
    if not woman:
        for e in (-1, 1): L((e*.20, -.12, .20), (e*.045, .06, -.44), .045, .040, .05)
    E((0, .19, .70), (.235, .165, .165), .09); L((-.165, .300, .570), (.165, .300, .570), .040*brow, k=.06)
    for e in (-1, 1): E((e*.130, .400, .488), (.088, .078, .052), .045, True)
    for e in (-1, 1):
        E((e*.124, .270, .496), (.070, .068, .066), .008); k = lambda P, r: [clay.add(q, .009*s) for q in bend([at_(e*x, y, z) for x, y, z in spline(P, 9)], r*s)]; k([(.058, .325, .484), (.085, .342, .512), (.128, .346, .523), (.168, .318, .514), (.196, .284, .490)], .0125); k([(.058, .325, .482), (.095, .333, .467), (.135, .328, .463), (.172, .304, .473), (.196, .284, .488)], .0085)
        E((e*.120, .342, .494), (.013, .012, .014), .004, True); L((e*.050, .352, .560), (e*.130, .352, .590), .020*brow, .022*brow, .025); L((e*.130, .352, .590), (e*.218, .275, .562), .022*brow, .013*brow, .025)
    n = nose; L((0, .335, .555), (0, .335 + .115*n, .390), .026, .034, .035); E((0, .335 + .125*n, .362), (.040, .042, .034), .025); L((0, .36, .345), (0, .43*n**.3, .352), .030, .018, .03)
    for e in (-1, 1): E((e*.046, .335 + .062*n, .350), (.027, .040, .026), .018); E((e*.024, .335 + .085*n, .326), (.012, .018, .012), .006, True); L((e*.075, .365, .345), (e*.118, .300, .235), .010*age, .012*age, .02, True) if age else None
    E((0, .305, .245), (.115*f_, .075, .080), .05); L((-.082*lips*f_, .338, .238), (0, .385, .250), .017, .022, .016); L((.082*lips*f_, .338, .238), (0, .385, .250), .017, .022, .016); L((-.066*lips*f_, .336, .205), (.066*lips*f_, .336, .205), .025, k=.018); E((0, .355, .205), (.055, .030, .023), .012)
    L((-.098*f_, .335, .226), (0, .400, .226), .0085, k=.010, cut=True); L((.098*f_, .335, .226), (0, .400, .226), .0085, k=.010, cut=True); L((-.05, .37, .155), (.05, .37, .155), .024, k=.03, cut=True)
    if ears:
        for e in (-1, 1): E((e*.300, -.045, .450), (.032, .072, .110), .02); [clay.add(q, .012*s) for q in bend([at_(e*x, y, z) for x, y, z in spline([(.312, .0, .42), (.325, .005, .52), (.340, -.05, .565), (.345, -.105, .51), (.328, -.08, .41), (.312, -.03, .345)], 14)], .015*s)]
    if moustache:
        for e in (-1, 1): [clay.add(q, .02*s) for q in bend([at_(e*.012, .405, .292), at_(e*.075, .402, .272), at_(e*.150, .335, .215)], [.030*moustache*s, .034*moustache*s, .012*s])]
    if beard: beard(at_, clay, s, R)
    if hair: hair(at_, clay, s, R)
    return at_


def beard(long=.25, wide=.21, curls=9, thick=.12, side=True, seed=0):
    """A beard with curled strands. long: how far below the chin."""
    def fn(at_, b, s, R):
        b.add(egg(at_(0, .20, .035), V3(wide, thick + .05, .19)*s, R), .06*s); b.add(egg(at_(0, .23, .02 - long*.45), V3(wide*.74, thick, .05 + long*.62)*s, R), .06*s)
        if side:
            for e in (-1, 1): b.add(limb(at_(e*.245, .04, .44), at_(e*.205, .15, .10), .050*s, .075*s), .05*s)
        r = np.random.default_rng(seed)
        for row in range(4):
            for i in range(curls):
                u = (i + .5*(row % 2))/(curls - 1)*2 - 1; z = .17 - row*(.17 + long)/3.6; x = u*(.26 - .035*row); y = .40 - .25*u*u; q = .02*(1 if (i + row) % 2 else -1); b.fold([at_(x, y, z + .05), at_(x*.96 + q, y, z - .02), at_(x*.88 - q, y, z - .13 - long*.12)], .026*s, .030*s, .2, (.2, .2))
    return fn


def strands(A, M, B, n, h=.03, seed=0, wild=.4):
    """Hair combed from line A over M to B, all in head units."""
    return lambda at_, b, s, R: b.gather([at_(*p) for p in A], [at_(*p) for p in B], n, h*s, mid=[at_(*p) for p in M], seed=seed, wild=wild, ends=(.15, .15))


# --- clothes on bones ------------------------------------------------------------------------------------------------------------------------------
def _frame(a, b, c, side):
    """At a joint b between a and c: along the first bone, along the second, to the inner side of the bend, to the side."""
    a, b, c = V3(*a), V3(*b), V3(*c); u, f = unit(b - a), unit(c - b); i = unit(a - b) + unit(c - b); i = unit(i) if np.linalg.norm(i) > .25 else unit(V3(*side) - (V3(*side)@u)*u); return a, b, c, u, f, i, unit(np.cross(u, i))


def sleeve(b, sh, el, wr, r=(.080, .068, .052), h=.017, cuff=True, k=.03, seed=0, inner=(0, 1, 0), folds=True):
    """An arm in a sleeve, from shoulder over elbow to wrist: cloth packs on the inner side of the elbow and pulls from there over both sides. inner: which way the elbow would bend, for a straight arm."""
    a, e, c, u, f, i, s = _frame(sh, el, wr, inner); b.add(limb(a, e, r[0], r[1]), k); b.add(limb(e, c, r[1], r[2]), .03); b.add(egg(e - i*.012, r[1]*1.04), .02)
    if folds:
        q = np.random.default_rng(seed)
        for w in (-1, 1):
            for j in range(3): d = .012 + .045*j + .012*q.random(); b.fold([e + i*r[1]*.95 - u*d*.6, e + s*w*r[1] - u*d*1.5, e - i*r[1]*.8 + s*w*r[1]*.4 - u*d*2.3], .017, h*(1 - .18*j), .5, (.1, .35), out=0); b.fold([e + i*r[1]*.95 + f*d*.6, e + s*w*r[1]*.95 + f*d*1.4, e - i*r[1]*.7 + s*w*r[1]*.5 + f*d*2.4], .016, h*(.9 - .2*j), .5, (.1, .35), out=0)
            b.fold([a + s*w*r[0]*.9 + u*.03, (a + e)/2 + s*w*r[0], e - i*r[1] + s*w*r[1]*.3 - u*.02], .024, h*.8, .4, (.3, .3), out=0)
        m = np.linalg.norm(c - e)
        for j in range(3): t = .40 + .20*j; p = e + (c - e)*t; b.fold([p + s*r[2], p + i*r[2]*(1 if j % 2 else -1) + f*m*.05, p - s*r[2] + f*m*.09], .015, h*.6, .5, (.3, .3), out=0)
    if cuff: b.add(loft([(c - f*.012, r[2]*1.06, r[2]*1.06), (c + f*.012, r[2]*1.10, r[2]*1.10)], front=i, n=2, spots=4), .004); b.add(limb(c, c + f*.022, r[2]*.72), .004)


def trouser(b, hip, kn, an, r=(.098, .080, .072), h=.020, k=.05, seed=0, toe=(0, 1), crease=True, shoe=True, flare=1.):
    """A leg in a trouser from hip over knee to ankle, and its shoe. Standing or sitting. toe: which way the foot points."""
    a, e, c, u, f, i, s = _frame(hip, kn, an, (0, -1, 0)); t = unit(V3(*toe, 0)); b.add(limb(a, e, r[0], r[1]), k); b.add(limb(e, c + V3(0, 0, .03), r[1], r[2]*flare), .03); q = np.random.default_rng(seed); bent = np.linalg.norm(unit(a - e) + unit(c - e)) > .8; L = np.linalg.norm(c - e)
    if bent:      # sitting: the cloth is tight over the knee and falls from it
        for w in (-1, 1):
            for j in range(3): b.fold([e + s*w*r[1]*(.35 + .28*j) - i*r[1]*.6, e + s*w*r[1] + f*L*(.25 + .08*j) + i*r[1]*(.3*j - .2), c + s*w*r[2]*.9 + i*r[2]*(.5*j - .4) + V3(0, 0, .05)], .020, h*(1.1 - .15*j), .4, (.25, .15), out=0)
            for j in range(3): d = .03 + .05*j; b.fold([e + i*r[1]*.7 - u*d*.5 + s*w*r[1]*.5, e + s*w*r[1] - u*d*1.4, e - i*r[1]*.7 + s*w*r[1]*.5 - u*d*2.6], .020, h*(.9 - .15*j), .5, (.15, .4), out=0)
            b.fold([a + s*w*r[0]*.6 - i*r[0]*.8, (a + e)/2 + s*w*r[0]*.8 - i*r[0]*.6, e + s*w*r[1]*.6 - i*r[1]*.8 - u*.05], .026, h*.8, .4, (.2, .4), out=0)
    else:
        for w in (-1, 1):
            for j in range(3): z = V3(0, 0, .05 - .05*j); b.fold([e + s*w*r[1] - i*.3*r[1] + z*1.6, e + i*r[1]*.4 + s*w*r[1]*.8 + z, e + i*r[1] + z*.4], .018, h*.8, .5, (.4, .1), out=0)
            b.fold([a + s*w*r[0]*.9 + u*.05, (a + e)/2 + s*w*r[0]*.8 - i*r[0]*.4, e + s*w*r[1]*.3 - i*r[1] - u*.04], .026, h*.8, .4, (.2, .4), out=0); b.fold([e + s*w*r[1]*.9 + u*.02, (e + c)/2 + s*w*r[2] - i*r[2]*.3, c + s*w*r[2]*.6 - i*r[2] + V3(0, 0, .06)], .024, h*.8, .4, (.3, .2), out=0)
    if crease: b.fold([a - i*r[0] + u*.1, e - i*r[1], c + unit(V3(*t[:2], .0))*r[2] + V3(0, 0, .05)], .012, h*.45, 0, (.3, .1), out=0) if not bent else b.fold([e - i*r[1]*.8 + f*.02, c + t*r[2] + V3(0, 0, .04)], .012, h*.45, 0, (.1, .1), out=0)
    g = unit(np.cross(t, (0, 0, 1)))
    for j in range(2): z = V3(0, 0, .035 + .038*j); b.fold([c + g*r[2]*flare + z*1.7, c + t*r[2]*flare + z, c - g*r[2]*flare + z*1.7], .016, h*.55, .5, (.25, .25), out=0)      # breaks over the shoe
    if shoe: z = c[2]; b.add(limb(c + V3(0, 0, -z + .045) - t*.045, c + V3(0, 0, -z + .036) + t*.155, .052, .042), .02); b.add(limb(c + V3(0, 0, -z + .08), c + V3(0, 0, -z + .05) + t*.07, .050, .044), .02); b.add(block(c + V3(0, 0, -z + .010) + t*.055, (.050, .152, .013), np.stack([g*[1, 1, 1], t, V3(0, 0, 1)], 1), .008), .008)


def lapels(b, z0=1.12, z1=1.47, wide=.075, y=.14, shirt=True, tie=True, x0=.0):
    """The open neck of a jacket: a V cut into the chest, shirt and tie in it, turned-over edges."""
    if shirt:
        b.fold([(x0, y, z0 + .02), (0, y, (z0 + z1)/2), (0, y - .03, z1 + .02)], (.02, .055), -.020, 0, (.05, 0))
        if tie: b.fold([(x0, y, z0 + .03), (0, y, (z0 + z1)/2), (0, y - .02, z1 + .01)], (.026, .016), .016, 0, (.05, 0)); b.add(egg((0, y - .035, z1 + .015), (.022, .018, .020)), .006)
    for w in (-1, 1): b.fold([(x0 + w*.006, y, z0), (w*wide*.62, y, (z0 + z1)/2 + .01), (w*wide*.86, y - .04, z1 + .01), (w*wide*.75, -.06, z1 + .06)], (.020, .030), .020, .3*w, (.1, .1)); b.fold([(w*wide*.95, y - .03, z1 - .075), (w*wide*1.5, y - .03, z1 - .055)], .012, .012, 0, (.1, .1))


def collar(b, z=1.50, y=-.02, wide=.082, deep=.078, high=.05, open_=40):
    """A standing or turned collar round the neck, open in front."""
    b.add(loft([((0, y, z), wide, deep), ((0, y + .008, z + high), wide*.92, deep*.92)], n=2., shell=.016, spots=5, gap=lambda t: (np.full_like(t, 90 - open_/2), np.full_like(t, 90 + open_/2)) if open_ else (np.full_like(t, 270), np.full_like(t, 270.1))), .006)


def fist(b, wr, to, palm, s=.18, curl=1., thumb=1, k=.010): from figure import hand; hand(b, wr, to, palm, s, curl, .06, thumb, k)


def boulder(c, r, seed=0, planes=18, tight=.86, up=None):
    """A stone broken along flat planes: sharp edges, no two alike. r: half sizes. up: flat on top at this height."""
    q = np.random.default_rng(7000 + seed); c, r = V3(*c), np.asarray(r, float)*np.ones(3); i = np.arange(planes); z = 1 - 2*(i + .5)/planes; a = i*2.39996 + q.random()*6; N = np.stack([np.cos(a)*np.sqrt(1 - z*z), np.sin(a)*np.sqrt(1 - z*z), z], 1) + (q.random((planes, 3)) - .5)*.5; N /= np.linalg.norm(N, axis=1)[:, None]; D = tight + (1 - tight)*q.random(planes); m = r.min()
    def fn(X, Y, Z):
        x, y, z_ = (X - c[0])/r[0], (Y - c[1])/r[1], (Z - c[2])/r[2]; d = np.full(X.shape, -9., np.float32)
        for n, k in zip(N.astype(np.float32), D): g = np.linalg.norm(n/r); d = np.maximum(d, (n[0]*x + n[1]*y + n[2]*z_ - k)/g)
        return np.maximum(d, Z - up) if up is not None else d
    return fn, c - r*1.35, c + r*1.35


def chiselled(b, high=.02, size=.12, seed=0):
    """The skin of broken stone: small slanting planes all over."""
    I = np.nonzero(np.abs(b.f) < high*2 + 3*b.step); P = np.stack([b.ax[k][I[k]] for k in range(3)], 1).astype(np.float64); d = np.zeros(len(P))
    for o in range(2):
        q = size/(1 + 1.3*o); G = np.floor(P/q).astype(np.int64); best = np.full(len(P), 9.); h = np.zeros(len(P))
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    C = G + [x, y, z]; k = (C[:, 0]*73856093 ^ C[:, 1]*19349663 ^ C[:, 2]*83492791 ^ (seed + o)*7919) & 0x7fffffff; R = np.stack([(k*m_ % 9973)/9973. for m_ in (31, 57, 91, 13, 77, 43)], 1); v = P/q - C - R[:, :3]; e = (v*v).sum(1); n = e < best; best = np.where(n, e, best); h = np.where(n, (v*(R[:, 3:] - .5)*2.2).sum(1), h)
        d += h*high/(1 + o)
    b.f[I] -= d.astype(np.float32); return b
