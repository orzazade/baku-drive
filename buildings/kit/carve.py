"""Carved stone for rich fronts: tracery with holes of any shape, mouldings along any line, twisted ropes, leaves, capitals, masks, lace.
Built on mason.py: the same local axes (u to the right, d out of the wall, z up), the same colours, everything through `mason.put`."""
import numpy as np
from math import sin, cos, pi, tau, sqrt, atan2, hypot
import mason as m
from mason import TILE, trim, put, grid_faces, area

_seed = np.random.default_rng(1913)      # own dice: carving does not change what mason.py lays


# --- lines: every shape is an array of points (u, z) ------------------------------------------------------------------------------------
def arc(c, r, a, b, n=12, rz=None):
    """Points on a circle (or ellipse) from angle a to b, in degrees."""
    t = np.radians(np.linspace(a, b, n + 1)); return np.stack([c[0] + r*np.cos(t), c[1] + (rz or r)*np.sin(t)], 1)


def join(*parts):
    p = np.concatenate([np.atleast_2d(np.asarray(q, float)) for q in parts]); keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]; return p[keep]


def closed(p):
    """Against the clock, without a doubled last point."""
    p = join(p); p = p[:-1] if np.linalg.norm(p[0] - p[-1]) < 1e-6 else p; return p if area(p) > 0 else p[::-1]


def gothic(uc, w, z0, spring, high, n=10):
    """A pointed opening: two arcs that meet `high` above the springing line (w/2 is a half circle)."""
    h = w/2; R = (h*h + high*high)/(2*h); a = np.degrees(np.arcsin(min(1, high/R))) if high <= R else 90 + np.degrees(np.arccos(high/R)); right = arc((uc + h - R, spring), R, 0, a, n)
    left = right[::-1].copy(); left[:, 0] = 2*uc - left[:, 0]; right[-1, 0] = left[0, 0] = uc; return closed(join([(uc - h, z0), (uc + h, z0)], right, left))


def ogee(uc, w, z0, spring, high, n=8, turn=.55, lean=.62):
    """A pointed opening whose sides swing back outwards below the tip, as in Venice. turn: height of the swing, lean: how far in it lies there."""
    h = w/2; k = 14; t = np.linspace(0, 1, n*2 + 1)[:, None]
    a, b, c = np.array([h, 0]), np.array([h*(1 - lean), high*turn]), np.array([0, high]); s = (c - a)/np.linalg.norm(c - a)
    p, q = t[t <= .5]*2, (t[t >= .5] - .5)*2; p, q = p[:, None], q[:, None]; mid = np.array([h*.98, high*turn*.62]); low = (1 - p)**2*a + 2*p*(1 - p)*mid + p**2*b; d = b - mid; up = (1 - q)**2*b + 2*q*(1 - q)*(b + d*.55) + q**2*c
    r = join(low, up); r[-1, 0] = 0; left = r[::-1]*[-1, 1]; return closed(join([(uc - h, z0), (uc + h, z0)], r + [uc, spring], left + [uc, spring]))


def foils(c, r, k=4, turn=45., lobe=.56, n=9, cusp=1.):
    """A flower of k round lobes in a circle of radius r: quatrefoil, trefoil, cinquefoil. lobe: radius of a lobe against r."""
    q = r*lobe; e = r - q; half = pi/k; x = e*cos(half); y = e*sin(half); reach = sqrt(max(q*q - y*y, 0)) if q > y else 0; inner = x + reach                # where two lobes meet
    a = atan2(inner*sin(half), inner*cos(half) - e); out = []
    for i in range(k): w = np.radians(turn) + tau*i/k; t = np.linspace(-a, a, n + 1)[:-1] if q > y else np.linspace(-pi/2 - half, pi/2 + half, n + 1); out.append(np.stack([c[0] + e*cos(w) + q*np.cos(w + t), c[1] + e*sin(w) + q*np.sin(w + t)], 1))
    return closed(np.concatenate(out))


def inset(p, o):
    """A closed line moved outwards by o (inwards if negative), corners on the mitre; works for hollow shapes too while o is small."""
    p = closed(p); t = np.roll(p, -1, 0) - p; t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); v = n + np.roll(n, 1, 0); return p + o*v/np.maximum((v*n).sum(1), .45)[:, None]


# --- plates with holes ----------------------------------------------------------------------------------------------------------------------
def fill(rings):
    """Triangles of a flat shape: the first line is its edge, the others are holes."""
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    P = np.concatenate(rings); E, k = [], 0
    for r in rings: E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]; k += len(r)
    v, _, f, src, _, _ = delaunay_2d_cdt([Vector(q) for q in P.tolist()], E, [], 0, 1e-7); V = np.array([tuple(q) for q in v]); F = np.array([t for t in f if len(t) == 3], np.int64).reshape(-1, 3)
    c = V[F].mean(1); inside = np.zeros(len(c), bool)
    for r in rings:
        a, b = r, np.roll(r, -1, 0)
        for i in range(0, len(c), 4096):
            x, y = c[i:i + 4096, 0][:, None], c[i:i + 4096, 1][:, None]; hit = ((a[:, 1] > y) != (b[:, 1] > y)); s = np.where(hit, (b[:, 0] - a[:, 0])*(y - a[:, 1])/np.where(hit, b[:, 1] - a[:, 1], 1) + a[:, 0], 0); inside[i:i + 4096] ^= (hit & (x < s)).sum(1) % 2 == 1
    return V, F[inside]


def edge(p, prof, d, mat='HeroStone', tone=None, shut=True, soft=.80, scale=1., dirt=None, run0=0., skip=None, stone=None, ends=False):
    """A profile drawn along a line in the wall plane. prof: (o, h), o to the right of the way you walk (outwards of a shape against the
    clock), h out of the wall. Bends softer than `soft` are shaded round, others keep a sharp corner. skip(mid) -> True leaves a piece out.
    stone: a new stone, with its own shade, after so many metres. ends: an open line gets a flat face at both ends."""
    p = closed(p) if shut else join(p); n = len(p); mm = n if shut else n - 1; q = np.roll(p, -1, 0); t = (q - p)[:mm]; ln = np.linalg.norm(t, axis=1); t = t/ln[:, None]; en = np.stack([t[:, 1], -t[:, 0]], 1)
    before = np.roll(en, 1, 0) if shut else np.concatenate([en[:1], en]); after = en if shut else np.concatenate([en, en[-1:]]); v = before + after; mit = v/np.maximum((v*after).sum(1), .40)[:, None]; cs = (before*after).sum(1); vn = v/np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None]
    pr = np.array(prof, float); sg = np.diff(pr, axis=0); sl = np.linalg.norm(sg, axis=1); ok = sl > 1e-7; wo, wd = -sg[:, 1]/np.maximum(sl, 1e-9), sg[:, 0]/np.maximum(sl, 1e-9)
    # which way the profile looks: out of the wall; a profile that climbs first looks to its own left
    i = np.arange(mm); j = (i + 1) % n; na = np.where((cs[i] > soft)[:, None], vn[i], en); nb = np.where((cs[j] > soft)[:, None], vn[j], en); s = np.concatenate([[0], np.cumsum(ln)]) + run0; o = _seed.random(2)*5; around_ = np.concatenate([[0], np.cumsum(sl)])
    if skip is not None: keep = ~np.array([bool(skip(x)) for x in (p[:mm] + q[:mm])/2]); i, j, na, nb, S0, S1 = i[keep], j[keep], na[keep], nb[keep], s[:-1][keep], s[1:][keep]
    else: S0, S1 = s[:-1], s[1:]
    if not len(i): return
    tone = trim(1)[0] if tone is None and not stone else tone; tone = trim(int(s[-1]/stone) + 2)[((S0 + S1)/2/stone).astype(int)].repeat(4, 0) if tone is None else np.asarray(tone, float); VV, NN, UU, CC = [], [], [], []
    def smooth(k, e):
        k2 = k + e
        if 0 <= k2 < len(sg) and ok[k2]:
            a = np.array([wo[k], wd[k]]); b = np.array([wo[k2], wd[k2]])
            if a@b > .72: c = a + b; return c/np.linalg.norm(c)
        return np.array([wo[k], wd[k]])
    for k in np.nonzero(ok)[0]:
        A, B = smooth(k, -1), smooth(k, 1); a0, a1 = p[i] + pr[k][0]*mit[i], p[j] + pr[k][0]*mit[j]; b0, b1 = p[i] + pr[k + 1][0]*mit[i], p[j] + pr[k + 1][0]*mit[j]
        q_ = np.stack([a0, a1, b1, b0], 1); h = np.array([pr[k][1], pr[k][1], pr[k + 1][1], pr[k + 1][1]]) + d; VV.append(np.stack([q_[..., 0], np.tile(h, (len(i), 1)), q_[..., 1]], 2).reshape(-1, 3))
        nn = np.stack([na*A[0], nb*A[0], nb*B[0], na*B[0]], 1); hh = np.tile([A[1], A[1], B[1], B[1]], (len(i), 1)); NN.append(np.stack([nn[..., 0], hh, nn[..., 1]], 2).reshape(-1, 3))
        UU.append(np.stack([np.stack([S0, S1, S1, S0], 1), np.tile([around_[k], around_[k], around_[k + 1], around_[k + 1]], (len(i), 1))], 2).reshape(-1, 2)); shade = 1. if dirt is None else dirt[k]; CC.append(np.broadcast_to(tone*shade, (len(i)*4, 3)))
    V = np.concatenate(VV); put(mat, V, np.concatenate(NN), m.quads(len(V)//4), (np.concatenate(UU)*scale + o)/TILE, np.concatenate(CC))
    if ends and not shut:
        from mathutils.geometry import tessellate_polygon
        from mathutils import Vector
        f = [tuple(x) for x in tessellate_polygon([[Vector((a, b, 0)) for a, b in pr]])]
        for e, k, sg in ((0, 0, -1), (n - 1, mm - 1, 1)): q_ = p[e] + pr[:, :1]*mit[e]; put(mat, np.stack([q_[:, 0], d + pr[:, 1], q_[:, 1]], 1), np.tile([t[k][0]*sg, 0, t[k][1]*sg], (len(pr), 1)), f, pr/TILE, tone[0 if sg < 0 else -1])


def plate(outer, holes, d0, d1, bevel=.012, mat='HeroStone', tone=None, back=False, rim=True, hole_prof=None, uv=None, side=True):
    """A slab of stone with holes of any shape, front at d1, the holes cut down to d0. bevel: worn edge. hole_prof: a profile (o inwards into
    the stone, depth below the front) in place of the plain worn edge. rim: the outer side too. back: closed behind as well."""
    outer = closed(outer); holes = [closed(h) for h in holes]; tone = trim(1)[0] if tone is None else np.asarray(tone, float)
    prof = hole_prof or ([(0, bevel), (bevel, 0)] if bevel else [(0, 0)]); wide, o = prof[-1][0], _seed.random(2)*5
    R = [inset(outer, -bevel) if rim and bevel else outer] + [inset(h, wide) if wide else h for h in holes]; V, F = fill(R)
    put(mat, np.stack([V[:, 0], np.full(len(V), d1), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, (V + o)/TILE, tone)
    if back: V, F = fill([outer] + holes); put(mat, np.stack([V[:, 0], np.full(len(V), d0), V[:, 1]], 1), np.tile([0, -1., 0], (len(V), 1)), F, (V + o)/TILE, tone*.8)
    if side:
        for h in holes: edge(h, [(0, d0 - d1), *[(a, -b) for a, b in prof]], d1, mat, tone)
    if rim: edge(outer, [(-bevel, 0), (0, -bevel), (0, d0 - d1)] if bevel else [(0, 0), (0, d0 - d1)], d1, mat, tone)


# --- things that turn ------------------------------------------------------------------------------------------------------------------------
def _frames(p):
    p = np.asarray(p, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; a = np.cross(t, [0, 1., 0]); bad = np.linalg.norm(a, axis=1) < .05; a[bad] = [1, 0, 0]; a -= (a*t).sum(1)[:, None]*t; a /= np.linalg.norm(a, axis=1)[:, None]; return p, t, a, np.cross(t, a)


def rope(path, r, pitch=None, strands=3, deep=.30, step=None, per=5, mat='HeroStone', tone=None, hand=1, caps=False, turn=0.):
    """A twisted cable through points (u, d, z): the grid turns with the strands, so their edges stay sharp. pitch: metres for one full turn.
    hand: 1 or -1, the way it winds. per: faces across one strand."""
    p = np.asarray(path, float); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; pitch = pitch or r*5.; step = step or pitch/14; k = max(3, int(ln[-1]/step) + 1); s = np.linspace(0, ln[-1], k); p = np.stack([np.interp(s, ln, p[:, i]) for i in range(3)], 1)
    p, t, a, b = _frames(p); n = strands*per; q = np.arange(n + 1)/per; w = q*tau/strands; c = np.abs(np.sin(pi*q)); c[np.arange(0, n + 1, per)] = 0; R = r*(1 - deep + deep*c**.55); W = w[None] + turn + hand*tau*s[:, None]/pitch
    D = a[:, None]*np.cos(W)[..., None] + b[:, None]*np.sin(W)[..., None]; V = p[:, None] + D*R[None, :, None]; dv = np.gradient(V, axis=0); VV, NN = [], []
    A, B = V[:, :-1], V[:, 1:]; f = np.cross(B - A, dv[:, :-1] + dv[:, 1:]); f *= np.sign((f*(D[:, :-1] + D[:, 1:])).sum(2))[..., None]; f /= np.maximum(np.linalg.norm(f, axis=2), 1e-12)[..., None]      # one look for each strip
    tone = trim(1)[0] if tone is None else np.asarray(tone, float); o = _seed.random(2)*5
    for g in range(strands):                                                   # every strand is a strip of its own: its edges stay sharp, its back is round
        i = np.arange(g*per, (g + 1)*per + 1); N = np.zeros((k, per + 1, 3)); N[:, :-1] += f[:, i[:-1]]; N[:, 1:] += f[:, i[:-1]]; N /= np.linalg.norm(N, axis=2)[..., None]; C = tone*(.60 + .40*c[i]**.6)[None, :, None]*np.ones((k, 1, 1))
        put(mat, V[:, i].reshape(-1, 3), N.reshape(-1, 3), grid_faces(per + 1, k), (np.stack([np.tile(w[i]*r, (k, 1)), np.tile(s[:, None], (1, per + 1))], 2) + o).reshape(-1, 2)/TILE, C.reshape(-1, 3))
    if caps:
        for e, sg in ((0, -1), (-1, 1)): put(mat, np.concatenate([V[e], p[e][None]]), np.tile(t[e]*sg, (n + 2, 1)), [[i, i + 1, n + 1] for i in range(n)], np.zeros((n + 2, 2)), tone)


def bumpy(u, d, z0, z1, shape, nt=48, nz=24, mat='HeroStone', tone=None, sweep=(0., 360.), square=None, top=False, foot=False, zs=None):
    """A body about an upright line whose radius is shape(angle, t), t from 0 at z0 to 1 at z1: capitals, vases with fluting, cones with leaves."""
    full = sweep[1] - sweep[0] >= 359.9; w = np.radians(np.linspace(*sweep, nt + 1)); t = np.linspace(0, 1, nz + 1) if zs is None else np.asarray(zs, float); W, T = np.meshgrid(w, t); R = shape(W, T); us, ds = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(d, float)); ds = np.broadcast_to(ds, us.shape)
    V = np.stack([R*np.cos(W), R*np.sin(W), z0 + (z1 - z0)*T], 2); du, dv = np.gradient(V, axis=1), np.gradient(V, axis=0)
    if full: q = (V[:, 1] - V[:, -2])/2; du[:, 0], du[:, -1] = q, q
    N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-12)[..., None]; base = R.min(); k = len(t); F = grid_faces(nt + 1, k); uv = np.stack([W*R.mean(), V[..., 2]], 2).reshape(-1, 2)
    mean = R.mean(1, keepdims=True); dark = np.clip(1 + (R - mean)/np.maximum(mean, 1e-6)*.9, .62, 1.05).reshape(-1)
    for x, y in zip(us, ds):
        to = trim(1)[0] if tone is None else np.asarray(tone, float); P = V.reshape(-1, 3) + [x, y, 0]; put(mat, P, N.reshape(-1, 3), F, (uv + _seed.random(2)*5)/TILE, to*dark[:, None])
        for e, sg, on in ((0, -1, foot), (-1, 1, top)):
            if on: q = V[e] + [x, y, 0]; put(mat, np.concatenate([q, [[x, y, q[0, 2]]]]), np.tile([0, 0, sg], (nt + 2, 1)), [[i, i + 1, nt + 1] for i in range(nt)], np.concatenate([q[:, :2], [[x, y]]])/TILE, to)


# --- carving as heights over the wall ---------------------------------------------------------------------------------------------------------
def stroke(P, line, width, high=1., round_=.5):
    """Height at the points P (…, 2) of one cut of the chisel: along `line`, as wide as `width` (one number or one for each point)."""
    line = np.asarray(line, float); w = np.broadcast_to(np.asarray(width, float), (len(line),)); out = np.zeros(P.shape[:-1]); lo, hi = line.min(0) - w.max(), line.max(0) + w.max(); near = np.all((P > lo) & (P < hi), -1)
    if not near.any(): return out
    q = P[near]; best = np.zeros(len(q))
    for a, b, r0, r1 in zip(line[:-1], line[1:], w[:-1], w[1:]):
        v = b - a; t = np.clip(((q - a)@v)/max(v@v, 1e-12), 0, 1); r = r0 + (r1 - r0)*t; x = 1 - ((q - a - t[:, None]*v)**2).sum(1)/np.maximum(r*r, 1e-10); best = np.maximum(best, np.where(x > 0, np.maximum(x, 0)**round_*(r/max(w.max(), 1e-9))**.5, 0))
    out[near] = best*high; return out


def leaf(P, foot, tip, wide, high=1., lobes=2, curl=0.):
    """An acanthus leaf: a middle rib and side lobes that lean to the tip."""
    foot, tip = np.asarray(foot, float), np.asarray(tip, float); v = tip - foot; l = np.linalg.norm(v); v /= l; s = np.array([-v[1], v[0]]); t = np.linspace(0, 1, 7); mid = foot + v*(t*l)[:, None] + s*(curl*l*t**2)[:, None]
    h = stroke(P, mid, wide*.34*np.sin(pi*np.clip(t*.86 + .12, 0, 1))**.7 + wide*.02, high)
    for i in range(lobes):
        a = foot + v*l*(.10 + .66*i/lobes) + s*curl*l*(.10 + .66*i/lobes)**2; r = wide*(.62 - .24*abs(i/max(lobes - 1, 1) - .35)); q = l*.30
        for e in (-1, 1): h = np.maximum(h, stroke(P, [a, a + s*e*r*.55 + v*q*.45, a + s*e*r + v*q*1.05], [wide*.10, wide*.17, wide*.05], high*.86))
    return h*(1 - .42*(stroke(P, mid, wide*.045, 1., 1.) > 0))


def ribbon(P, line, width, high=1.):
    """A flat band with a fold along each side, for bows and flying ends. width: one number or one for each point."""
    w = np.asarray(width, float); a = stroke(P, line, w, 1., .16); g = stroke(P, line, w*.52, 1., .5); return high*np.where(a > 0, a*(.62 + .38*np.clip(1 - g*1.5, 0, 1)), 0)


def curl(c, r, a0, turns=1.35, n=26, hand=1, end=.16):
    """A spiral from the outside to its eye."""
    t = np.linspace(0, 1, n); w = np.radians(a0) + hand*tau*turns*t; q = r*(1 - (1 - end)*t**.8); return np.stack([c[0] + q*np.cos(w), c[1] + q*np.sin(w)], 1)


def relief(u0, u1, z0, z1, heights, d, high, step=.012, mat='HeroStone', tone=None, dark=.55, sink=.010, cut=None):
    """Lays carved work on a wall. heights(P) gives 0..1 at the points (u, z); where it is 0 the wall stays bare. The rim of the carving goes `sink` into the
    wall. cut(P): True where the carving may be."""
    nu, nz = max(2, round((u1 - u0)/step)), max(2, round((z1 - z0)/step)); U, Z = np.meshgrid(np.linspace(u0, u1, nu + 1), np.linspace(z0, z1, nz + 1)); P = np.stack([U, Z], 2); H = np.clip(heights(P), 0, None)
    if cut is not None: H = np.where(cut(P), H, 0)
    H[[0, -1]] = 0; H[:, [0, -1]] = 0; Y = d + np.where(H > 0, H*high, -sink); gu = np.gradient(Y, axis=1)/((u1 - u0)/nu); gz = np.gradient(Y, axis=0)/((z1 - z0)/nz); N = np.stack([-gu, np.ones_like(gu), -gz], 2); N /= np.linalg.norm(N, axis=2)[..., None]
    F = grid_faces(nu + 1, nz + 1); on = H.ravel() > 0; F = F[on[F].any(1)]
    if not len(F): return
    used = np.zeros(H.size, bool); used[F] = True; new = np.cumsum(used) - 1; tone = trim(1)[0] if tone is None else np.asarray(tone, float); flat_ = np.gradient(np.gradient(H, axis=0), axis=0) + np.gradient(np.gradient(H, axis=1), axis=1)
    c = np.clip(1 - dark*(1 - np.clip(H/max(H.max(), 1e-9), 0, 1))**2 - np.clip(flat_*1.2, 0, .3), .3, 1.05); put(mat, np.stack([U, Y, Z], 2).reshape(-1, 3)[used], N.reshape(-1, 3)[used], new[F], (P.reshape(-1, 2)[used] + _seed.random(2)*5)/TILE, tone*c.ravel()[used][:, None])


def tiles(rings, d, uv, mat='HeroTile', tone=(1., 1., 1.)):
    """A flat piece of a picture: rings as in `fill`; uv(points) -> places in the picture."""
    V, F = fill([closed(r) for r in rings]); put(mat, np.stack([V[:, 0], np.full(len(V), d), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, uv(V), tone)


# --- small things in rows -------------------------------------------------------------------------------------------------------------------
def billets(line, r, length, pitch, d, mat='HeroStone', n=6, first=.5):
    """Short half round rolls lying along a line in the wall plane, as round Venetian window frames."""
    p = join(line); V, N, F, C, b = [], [], [], [], 0; w = np.linspace(0, pi, n + 1)
    for a, e in zip(p[:-1], p[1:]):
        t = e - a; l = np.linalg.norm(t); t /= l; s = np.array([t[1], -t[0]]); k = max(1, round(l/pitch))
        for i in range(k):
            c = a + t*l*(i + first)/k; tone = trim(1)[0]
            for q, sg in ((-length/2, -1), (length/2, 1)):
                rim = [np.array([*(c + t*q + s*r*cos(x)), d + r*sin(x)]) for x in w]; V += [(x[0], x[2], x[1]) for x in rim] + [(x[0], x[2], x[1]) for x in rim]
                N += [(s[0]*cos(x), sin(x), s[1]*cos(x)) for x in w] + [(t[0]*sg, 0, t[1]*sg)]*(n + 1)
            m_ = n + 1; F += [(b + j, b + j + 1, b + 2*m_ + j + 1) for j in range(n)] + [(b + j, b + 2*m_ + j + 1, b + 2*m_ + j) for j in range(n)] + [(b + e_ + 0, b + e_ + j, b + e_ + j + 1) for e_ in (m_, 3*m_) for j in range(1, n)]; C += [tone]*(4*m_); b += 4*m_
    V = np.array(V); put(mat, V, N, F, V[:, [0, 2]]/TILE, C)


def balls(P, r, n=8, mat='HeroStone', tone=None, squash=1.):
    """Many equal balls: beads, berries, finials."""
    P = np.atleast_2d(np.asarray(P, float)); k = max(3, n//2 + 1); a, b = np.meshgrid(np.linspace(0, tau, n + 1), np.linspace(-pi/2, pi/2, k + 1)); N = np.stack([np.cos(b)*np.cos(a), np.cos(b)*np.sin(a), np.sin(b)], 2).reshape(-1, 3); F = grid_faces(n + 1, k + 1); q = N[F]; F = F[np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-6]
    r = np.broadcast_to(np.asarray(r, float), (len(P),)); V = (P[:, None] + N[None]*r[:, None, None]*[1, 1, squash]).reshape(-1, 3); T = trim(len(P)) if tone is None else np.broadcast_to(np.asarray(tone, float), (len(P), 3))
    put(mat, V, np.tile(N, (len(P), 1)), (F[None] + np.arange(len(P))[:, None, None]*len(N)).reshape(-1, 3), V[:, [0, 2]]/TILE, np.repeat(T, len(N), 0))


def leaves(rows=((.46, 8, 0.), (.84, 8, .5)), foot=.62, flare=.38, out=.20):
    """The radius of a leafy capital for `bumpy`, 1 = its widest. rows: (height of the tips, number of leaves, turn in leaves)."""
    def shape(w, t):
        r = foot + flare*np.clip(t, 0, 1)**2.6
        for z, n, turn in rows:
            x = (w*n/tau + turn) % 1 - .5; q = np.clip(t/z, 0, 1); wide = .46*np.sin(pi*np.clip(q*.80 + .14, 0, 1))**.6; k = np.clip(1 - (x/np.maximum(wide, 1e-3))**2, 0, 1)**.5; tip = np.where(t <= z, out*q**3.2, out*np.clip(1 - (t - z)/.09, 0, 1)); r = r + k*(tip + .055*np.sin(pi*q)*(t <= z))*(1 - .30*np.exp(-(x/.05)**2)) + .018*np.cos(x*44)*k*(t <= z)
        return r
    return shape


def capital(us, ds, z0, z1, r, mat='HeroStone', square=None, nt=64, nz=18, rows=None, neck=True):
    """A capital with two rows of leaves, a ring below and a square slab on top. r: of the shaft."""
    us = np.atleast_1d(np.asarray(us, float)); h = z1 - z0; s = square or r*1.62
    if neck: m.turned(us, ds, [(0, z0 - h*.10), (r, z0 - h*.10), (r*1.16, z0 - h*.07), (r*1.16, z0 - h*.02), (r*1.02, z0), (0, z0)], 16, False)
    f = leaves(*([rows] if rows else [])); bumpy(us, ds, z0, z0 + h*.84, lambda w, t: f(w, t)*r*1.56, nt, nz, top=True, foot=True)
    ds_ = np.broadcast_to(np.asarray(ds, float), us.shape); boxes_ = np.stack([us, ds_, np.full(len(us), z0 + h*.90)], 1); m.boxes(boxes_, (2*s, 2*s, h*.13), bevel=.02); boxes_[:, 2] = z0 + h*.98; m.boxes(boxes_, (2.14*s, 2.14*s, h*.07), bevel=.01)


def arcade(u0, u1, z0, z1, n, d, thick=.14, post=.045, head=.42, slab=.07, mat='HeroStone', blind=None):
    """A breastwork of n small pointed arches on little columns. blind: how far behind a closed wall stands."""
    p = (u1 - u0)/n; zs = z1 - slab - (z1 - z0)*head*.72; w = p*.70; low = [(u0, zs)]
    for i in range(n): c = u0 + (i + .5)*p; g = gothic(c, w, zs - .01, zs + .02, w*.62, 5); g = g[g[:, 1] > zs + .005]; g = g[np.argsort(g[:, 0])]; low += [(c - w/2, zs), *map(tuple, g[1:-1]), (c + w/2, zs)]
    low.append((u1, zs)); plate([*low, (u1, z1 - slab), (u0, z1 - slab)], [], d - thick, d, .008, mat, back=blind is None); us = u0 + np.arange(1, n)*p; h = zs - z0; dd = d - thick/2
    m.turned(us, dd, [(post*1.7, z0), (post*1.7, z0 + .05), (post, z0 + .09), (post*.92, zs - .13), (post*1.25, zs - .115), (post*1.0, zs - .10), (post*1.75, zs - .025), (post*1.75, zs), (0, zs)], 8, False, mat)
    for a, b in ((u0, u0 + p*.5 - w*.5), (u1 - p*.5 + w*.5, u1)): m.box(a, b, d - thick, d, z0, zs, mat=mat)
    m.box(u0 - .03, u1 + .03, d - thick - .03, d + .04, z1 - slab, z1, mat=mat, bevel=.015)
    if blind is not None: m.flat([(u0, z0), (u1, z0), (u1, z1 - slab), (u0, z1 - slab)], d - blind, mat, m.TRIM*.72)


def bars(lines, wide, d, thick, mat='HeroStone', tone=None, crown=.35):
    """Thin stone bars along open or closed lines, for tracery: a ridge in front, flat sides. Lines: (points, closed?)."""
    for i, (p, shut) in enumerate(lines):
        e = .0015*(i % 4); h = wide/2; edge(p, [(-h, -thick), (-h, -h*.55 + e), (-h*crown, e), (h*crown, e), (h, -h*.55 + e), (h, -thick)], d, mat, tone, shut, ends=True)


def dish(c, prof, a0, a1, n, d, limit=None, mat='HeroStone', tone=None, stone=None):
    """A profile turned round a point c in the wall plane: rings of round windows, arcs of ogee arches. prof: (radius, height), from the inside out. limit(angle)
    -> the radius where another piece takes over: there the profile is cut, so that two rings meet in a clean valley."""
    w = np.radians(np.linspace(a0, a1, n + 1))
    if limit is not None:                                  # a corner exactly where a line of the profile runs into the cut, so that both sides meet
        more = []
        for r_ in {p[0] for p in prof}:
            for x, y in zip(w[:-1], w[1:]):
                if (limit(x) - r_)*(limit(y) - r_) < 0:
                    for _ in range(50): z = (x + y)/2; x, y = (z, y) if (limit(x) - r_)*(limit(z) - r_) > 0 else (x, z)
                    more.append((x + y)/2)
        w = np.array(sorted([*w, *more], reverse=bool(a1 < a0))); w = w[np.r_[True, np.abs(np.diff(w)) > 1e-7]]; n = len(w) - 1
    lim = np.full(n + 1, 1e9) if limit is None else np.array([limit(x) for x in w]); pr = np.array(prof, float); sg = np.diff(pr, axis=0); sl = np.linalg.norm(sg, axis=1); VV, NN, UU, CC = [], [], [], []; run = np.abs(np.r_[0, np.cumsum(np.diff(w))])*pr[:, 0].mean(); o = _seed.random(2)*5
    T = trim(1)[0] if tone is None and not stone else tone; T = trim(int(run[-1]/stone) + 2)[((run[1:] + run[:-1])/2/stone).astype(int)] if T is None else np.broadcast_to(T, (n, 3)); C, S = np.cos(w), np.sin(w); s0 = np.r_[0, np.cumsum(sl)]
    nrm = np.stack([-sg[:, 1], sg[:, 0]], 1)/np.maximum(sl, 1e-9)[:, None]; nrm[(sg[:, 0] < 1e-9) & (sg[:, 1] < 0)] = [1, 0]
    def soft(k, e): return (lambda v: v/np.linalg.norm(v))(nrm[k] + nrm[k + e]) if 0 <= k + e < len(sg) and nrm[k]@nrm[k + e] > .72 else nrm[k]
    for k in range(len(sg)):
        if sl[k] < 1e-7: continue
        R = [np.minimum(pr[k + e][0], lim) for e in (0, 1)]; keep = lim > pr[k][0] - 1e-9 if sg[k][0] > 1e-9 else lim >= pr[k][0]; H = [pr[k][1] + np.clip((r - pr[k][0])/max(sg[k][0], 1e-9), 0, 1)*sg[k][1] if sg[k][0] > 1e-9 else np.full(n + 1, pr[k + e][1]) for e, r in enumerate(R)]; i = np.nonzero(keep[:-1] | keep[1:])[0]; j = i + 1
        if not len(i): continue
        q = [(i, 0), (j, 0), (j, 1), (i, 1)]; VV.append(np.stack([np.stack([c[0] + R[e][x]*C[x], d + H[e][x], c[1] + R[e][x]*S[x]], 1) for x, e in q], 1).reshape(-1, 3)); m2 = (soft(k, -1), soft(k, 1)); NN.append(np.stack([np.stack([C[x]*m2[e][0], np.full(len(x), m2[e][1]), S[x]*m2[e][0]], 1) for x, e in q], 1).reshape(-1, 3))
        UU.append(np.stack([np.stack([run[x], np.full(len(x), s0[k + e])], 1) for x, e in q], 1).reshape(-1, 2)); CC.append(np.repeat(T[i], 4, 0))
    V = np.concatenate(VV); put(mat, V, np.concatenate(NN), m.quads(len(V)//4), (np.concatenate(UU) + o)/TILE, np.concatenate(CC))


# --- faces and fruit ------------------------------------------------------------------------------------------------------------------------------
def dome(P, c, rx, rz, high=1., p=.5):
    """A half egg on the wall."""
    x = 1 - ((P[..., 0] - c[0])/rx)**2 - ((P[..., 1] - c[1])/rz)**2; return np.where(x > 0, np.maximum(x, 0)**p, 0)*high


def dent(h, P, c, rx, rz, deep):
    return h - deep*np.exp(-(((P[..., 0] - c[0])/rx)**2 + ((P[..., 1] - c[1])/rz)**2)*1.6)


def mask(P, c, s, kind='man'):
    """A carved head for `relief`, chin to crown about 1.5 s high. kind: 'man' long face, moustache, waving beard and hair under a band; 'child' round
    face with locks; 'lion' brows, broad nose, open mouth, mane."""
    x, z = P[..., 0] - c[0], P[..., 1] - c[1]; Q = np.stack([x, z], -1)/s; a = np.abs(Q[..., 0]); A = np.stack([a, Q[..., 1]], -1); lion, man, child = [kind == k for k in ('lion', 'man', 'child')]
    fw = .30 if man else .34 if child else .37; h = dome(A, (0, .10), fw, .52 if man else .42, .74, .42); h = np.maximum(h, dome(A, (0, .30), fw*1.02, .30, .76, .45))
    h = np.maximum(h, dome(A, (.17, -.02), .13, .17, .80, .5)); h = dent(h, A, (.135, .165), .085, .055, .30); h = np.maximum(h, dome(A, (.135, .160), .062, .036, .62, .6)*(1 - .5*(dome(A, (.13, .16), .02, .02) > 0)))
    h = np.maximum(h, stroke(A, [(.02, .235), (.12, .275 + .05*lion), (.24, .225)], [.045, .05, .025], .86)); wide = .10 if lion else .06
    h = np.maximum(h, stroke(A, [(0, .27), (0, .10), (0, -.04)], [.040, .045, .070], 1.)); h = np.maximum(h, dome(A, (.045*(1 + lion*.6), -.045), wide*.8, .040, .90))
    if lion: h = dent(h, A, (0, -.23), .13, .10, .75); h = np.maximum(h, stroke(A, [(0, -.11), (.10, -.13), (.17, -.22), (.10, -.35), (0, -.38)], [.045, .06, .04, .045, .05], .84)); h = np.maximum(h, dome(A, (.05, -.165), .018, .035, .60)); h = np.maximum(h, dome(A, (0, -.27), .05, .05, .45))
    else: h = dent(h, A, (0, -.135), .09, .018, .30); h = np.maximum(h, dome(A, (0, -.115), .085, .022, .86)); h = np.maximum(h, dome(A, (0, -.165), .065, .026, .86)); h = np.maximum(h, dome(A, (0, -.27), .11, .08, .80))
    wave = lambda *q: np.array(q, float)
    if man:
        for q, w in ((wave((.02, -.10), (.12, -.13), (.20, -.22), (.24, -.36), (.18, -.46)), .050), (wave((.05, -.24), (.13, -.34), (.12, -.48), (.20, -.60), (.15, -.72)), .052), (wave((0, -.24), (.05, -.38), (.02, -.52), (.08, -.66), (.03, -.80)), .050), (wave((.26, -.10), (.30, -.26), (.26, -.42), (.31, -.56), (.24, -.66)), .055), (wave((.18, -.28), (.24, -.44), (.19, -.56), (.25, -.68)), .045)): h = np.maximum(h, stroke(A, q, [w, w*1.15, w*1.1, w, w*.55][:len(q)], .92))
        for i in range(5): r = .30 + .036*i; h = np.maximum(h, stroke(A, wave((.03 + .02*i, .50 + .02*i), (r*.75, .44 + .012*i), (r, .24), (r + .05*(-1)**i, .06), (r + .02, -.12), (r + .05*(-1)**i, -.28)), [.030, .036, .038, .040, .038, .028], .80 + .04*(i % 2)))
        h = np.maximum(h, stroke(A, wave((0, .56), (.18, .545), (.34, .47)), .050, .98)); h = np.maximum(h, dome(A, (0, .55), .36, .22, .84, .4)*(Q[..., 1] > .55))
    elif child:
        for i in range(4): t = .06 + .10*i; h = np.maximum(h, stroke(A, curl((t + .04, .47 - .30*t), .075, 200, .9, 12), np.linspace(.040, .026, 12), .92))
        h = np.maximum(h, stroke(A, wave((.34, .30), (.40, .10), (.36, -.10), (.44, -.26)), [.05, .055, .045, .02], .72)); h = np.maximum(h, stroke(A, wave((0, .70), (0, .52)), [.05, .07], .95))
    else:
        for i in range(9): t = np.radians(100 - 24*i); e = wave((.34*cos(t), .10 + .36*sin(t)), (.45*cos(t - .12), .10 + .47*sin(t - .12)), (.54*cos(t + .05), .10 + .56*sin(t + .05))); h = np.maximum(h, stroke(A, e, [.055, .060, .015], .70 + .08*(i % 2)))
    return np.clip(h, 0, 1)


def fruit(P, path, size, seed=0, step=1.9, high=1.):
    """A garland for `relief`: apples, berries and leaves along a line."""
    r = np.random.default_rng(seed); p = join(path); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; h = stroke(P, p, size*.16, .4*high); k = max(2, int(l[-1]/(size*step))); at_ = lambda s: np.array([np.interp(s, l, p[:, i]) for i in (0, 1)])
    for i in range(k):
        s = (i + .5)*l[-1]/k; q = at_(s); t = at_(s + .01) - at_(s - .01); t /= max(np.linalg.norm(t), 1e-9); n = np.array([-t[1], t[0]]); kind = r.integers(0, 3)
        for e in (-1, 1): a = q + n*e*size*.25; b = a + n*e*size*r.uniform(.55, .85) + t*size*r.uniform(-.7, .9); h = np.maximum(h, stroke(P, [a, (a + b)/2 + t*size*.12, b], [size*.14, size*.26, size*.04], .62*high)*(1 - .35*(stroke(P, [a, b], size*.035) > 0)))
        if kind == 0: h = np.maximum(h, dome(P, q, size*.48, size*.48, high)); h = dent(h, P, q - t*size*.12, size*.09, size*.09, .3*high)
        elif kind == 1:
            for j in range(7): w = tau*j/6; h = np.maximum(h, dome(P, q + (j > 0)*size*.27*np.array([cos(w), sin(w)]), size*.18, size*.18, high*(.98 if j == 0 else .84)))
        else:
            for e in (-1, 1): h = np.maximum(h, dome(P, q + n*e*size*.24 + t*size*.12*e, size*.32, size*.32, high*.92))
    return h
