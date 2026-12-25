"""Parts of a stone mosque: bodies of any plan that change on their way up, folded capitals, scalloped arches, cresting, balconies of minarets, ribbed domes, crescents.

Local axes are those of mason.py: u to the right seen from outside, d out of the wall, z up. Plans are lists of (u, d)."""
import numpy as np
from math import sin, cos, tan, pi, tau, sqrt, hypot, ceil, floor
import mason as m
import carve

_seed = np.random.default_rng(2014)


def tone(even=.045, mean=1.): return m.trim(1, even)[0]*mean


# --- plans ---------------------------------------------------------------------------------------------------------------------------------
def rect(w, d, u=0., v=0., cut=0.):
    """A rectangle, its corners cut off by `cut`."""
    a, b, c = w/2, d/2, min(cut, .29*min(w, d))
    p = [(a, -b), (a, b), (-a, b), (-a, -b)] if not c else [(a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b)]
    return np.array(p) + [u, v]


def round_(r, n=32, u=0., v=0., start=0.): t = start + tau*np.arange(n)/n; return np.stack([u + r*np.cos(t), v + r*np.sin(t)], 1)


def fluted(r, n, deep, per=6, hollow=True, start=0.):
    """A round plan with n hollow flutes and narrow ridges between them, or with n round shafts."""
    t = np.arange(n*per)/per; f = t % 1; w = np.where((f > .12) & (f < .88), np.sin((f - .12)/.76*pi), 0) if hollow else np.abs(np.sin(f*pi))
    q = r - deep*w if hollow else r - deep*(1 - w); a = start + t*tau/n; return np.stack([q*np.cos(a), q*np.sin(a)], 1)


def bundle(w, d, r, n=7, core=.0):
    """A square pier with a three-quarter round shaft at each corner and a flat between them."""
    a, b = w/2 - r, d/2 - r; P = []
    for cx, cy, s in ((a, b, -45), (-a, b, 45), (-a, -b, 135), (a, -b, 225)):
        t = np.radians(np.linspace(s, s + 180, n)); P += [(cx + r*cos(x), cy + r*sin(x)) for x in t]
        nxt = {-45: (0, b + r*.45 - core), 45: (-a - r*.45 + core, 0), 135: (0, -b - r*.45 + core), 225: (a + r*.45 - core, 0)}[s]
        c, q = np.array([cx, cy]), np.array(nxt); k = 0 if s in (-45, 135) else 1; e = [c.copy(), None]; far = np.array([-cx, cy]) if k == 0 else np.array([cx, -cy])
        p0, p1 = c.copy(), far.astype(float).copy(); p0[1 - k] = p1[1 - k] = q[1 - k]; g = np.sign(p1[k] - p0[k])*r*.92; p0[k] += g; p1[k] -= g; P += [tuple(p0), tuple(p1)]
    return np.array(P)


def pleats(w, d, n, deep, phase=0.):
    """A rectangle whose sides are folded into n teeth each; phase .5 turns ridges into hollows. The corners stay."""
    P = []
    for (ax, ay), (bx, by) in zip([(w/2, -d/2), (w/2, d/2), (-w/2, d/2), (-w/2, -d/2)], [(w/2, d/2), (-w/2, d/2), (-w/2, -d/2), (w/2, -d/2)]):
        t = np.arange(2*n)/(2*n); L = np.array([bx - ax, by - ay]); l = hypot(*L); nn = np.array([L[1], -L[0]])/l; dip = np.where(np.arange(2*n) % 2 == (1 if phase == 0 else 0), deep, 0.); dip[0] = 0
        P.append(np.array([ax, ay]) + L*t[:, None] - nn*dip[:, None])
    return np.concatenate(P)


# --- bodies --------------------------------------------------------------------------------------------------------------------------------
def loft(plans, zs, mat='HeroStone', col=None, soft=.80, top=True, foot=False, uv=None, shut=True, fit=None):
    """A skin over plans of the same number of points, one above the other. soft: neighbours whose normals agree by more are shaded round.
    top, foot: closed with a flat face. uv: (n rings, n points + 1, 2) for a picture of its own. shut=False: the plans are open lines."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    P = np.array([np.asarray(p, float) for p in plans]); a = .5*(P[:, :, 0]*np.roll(P[:, :, 1], -1, 1) - np.roll(P[:, :, 0], -1, 1)*P[:, :, 1]).sum(1)
    if shut and a[np.argmax(np.abs(a))] < 0: P = P[:, ::-1]
    R, n = P.shape[:2]; zs = np.asarray(zs, float); V = np.concatenate([P, np.broadcast_to(zs[:, None, None] if zs.ndim == 1 else zs[..., None], (R, n, 1))], 2); col = tone() if col is None else np.asarray(col, float)
    G = np.concatenate([V, V[:, :1]], 1) if shut else V; k = G.shape[1] - 1; T, S = G[:-1, 1:] - G[:-1, :-1] + G[1:, 1:] - G[1:, :-1], G[1:, :-1] - G[:-1, :-1] + G[1:, 1:] - G[:-1, 1:]
    N = np.cross(T, S); l = np.linalg.norm(N, axis=2, keepdims=True); N = N/np.maximum(l, 1e-12); size = np.minimum(l, 1.)
    out = np.zeros((R - 1, k, 4, 3)); at = [(0, 0), (0, 1), (1, 1), (1, 0)]
    for c, (di, dj) in enumerate(at):
        s = np.zeros((R - 1, k, 3))
        for ei in (di - 1, di):
            for ej in (dj - 1, dj):
                I = np.arange(R - 1) + ei; J = np.arange(k) + ej; good = (I >= 0) & (I < R - 1); gj = np.ones(k, bool) if shut else (J >= 0) & (J < k); Q = N[np.clip(I, 0, R - 2)][:, J % k if shut else np.clip(J, 0, k - 1)]
                w = ((Q*N).sum(2) > soft) & good[:, None] & gj[None]; s += Q*(w*1.)[..., None]
        out[:, :, c] = s/np.maximum(np.linalg.norm(s, axis=2, keepdims=True), 1e-9)
    if fit is not None: out = fit(G, out, at)
    ln = np.concatenate([np.zeros((R, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); up = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]); W = uv if uv is not None else np.stack([ln, np.broadcast_to(up[:, None], ln.shape)], 2)/m.TILE + _seed.random(2)*3
    q = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, A.shape[-1]); f = m.quads((R - 1)*k); C = np.broadcast_to(col, (R, G.shape[1], 3)) if np.ndim(col) < 3 else col
    m.put(mat, q(G), out.reshape(-1, 3), f, q(W), q(C))
    for on, i, s in ((top, -1, 1.), (foot, 0, -1.)):
        if on: m.put(mat, V[i], np.tile([0, 0, s], (n, 1)), tessellate_polygon([[Vector((x, y, 0)) for x, y in P[i]]]), P[i]/m.TILE, (col if np.ndim(col) < 3 else col[i].mean(0))*(.80 if s > 0 else .9))


def shaft(plan, rings, u=0., v=0., **k):
    """One plan drawn larger or smaller on its way up. rings: (scale or (scale u, scale d), z)."""
    k.update(top=True, foot=True); p = np.asarray(plan, float); loft([p*np.asarray(s, float) + [u, v] for s, _ in rings], [z for _, z in rings], **k)


def stacked(w, d, prof, u=0., v=0., cut=0., **k):
    """A rectangular body with a profile round it. prof: (out, z)."""
    P = [rect(w + 2*o, d + 2*o, u, v, cut) for o, _ in prof]; k.setdefault('soft', .97); loft(P, [z for _, z in prof], **k)


def turn(prof, u=0., v=0., n=24, start=0., **k):
    """A turned body. prof: (radius, z)."""
    loft([round_(max(r, .003), n, u, v, start) for r, _ in prof], [z for _, z in prof], **k)


def cuboids(c, size, mat='HeroStone', col=None, even=.05, sides='uUdzZ'):
    """Many plain blocks at once, five or six faces each. c: middles; size: one or many; sides: u U low and high u, d the front, D the back, z Z foot and top."""
    c = np.atleast_2d(np.array(c, float)); n = len(c); s = np.broadcast_to(np.asarray(size, float), (n, 3))/2; T = m.trim(n, even) if col is None else np.asarray(col, float)*(1 + _seed.normal(0, even, n))[:, None]
    F = {'u': ((-1, 0, 0), [(-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)]), 'U': ((1, 0, 0), [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]), 'd': ((0, 1, 0), [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)]),
         'D': ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]), 'z': ((0, 0, -1), [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)]), 'Z': ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)])}
    V = np.concatenate([(c[:, None] + s[:, None]*np.array(F[x][1], float)[None]).reshape(-1, 3) for x in sides]); N = np.concatenate([np.tile(F[x][0], (4*n, 1)) for x in sides]).astype(float)
    m.put(mat, V, N, m.quads(len(V)//4), (np.abs(N[:, :1]) > .5)*V[:, [1, 2]]/m.TILE + (np.abs(N[:, 1:2]) > .5)*V[:, [0, 2]]/m.TILE + (np.abs(N[:, 2:]) > .5)*V[:, [0, 1]]/m.TILE + _seed.random(2)*3, np.tile(np.repeat(T, 4, 0), (len(sides), 1)))


def copies(make, places):
    """Lays something once and then again at other places. places: (x, y, turn) as for `mason.at`."""
    o, u, d = m.here[-1]; first = {k: len(s['V']) for k, s in m.store.items()}; make(); new = {}
    for k, s in m.store.items():
        a = first.get(k, 0)
        if len(s['V']) > a: base = sum(len(v) for v in s['V'][:a]); new[k] = {c: np.concatenate(s[c][a:]) for c in 'VNFCJW'}; new[k]['UV'] = np.concatenate(s['UV'][a:]); new[k]['F'] = new[k]['F'] - base
        for c in ('V', 'N', 'F', 'UV', 'C', 'J', 'W'): del s[c][a:]
        s['n'] = sum(len(v) for v in s['V'])
    for i, (x, y, t) in enumerate(places):
        a = t*pi/2; c, s_ = cos(a), sin(a); R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]]); sh = o + u*x - d*y
        for k, w in new.items():
            s = m.store[k]; V = (w['V'].astype(float) - o)@R.T + sh; s['V'].append(V.astype(np.float32)); s['N'].append((w['N']@R.T).astype(np.float32)); s['F'].append(w['F'] + s['n']); s['UV'].append(w['UV'] + np.float32(0)); s['C'].append((w['C']*(1 + _seed.normal(0, .02))).astype(np.float32)); s['J'].append(w['J']); s['W'].append(w['W']); s['n'] += len(V)


# --- arches --------------------------------------------------------------------------------------------------------------------------------
def pointed(uc, w, z0, spring, high, n=14):
    """A Persian arch: round shoulders that run out straight into the tip. Against the clock from the foot at the left."""
    h = w/2; t = np.linspace(0, 1, n + 1); a = np.radians(62)*t; r = h*.66; c = (h - r); x = c + r*np.cos(a); y = r*np.sin(a); x1, y1 = x[-1], y[-1]; s = np.linspace(0, 1, max(3, n//2) + 1)[1:]; slope = (-sin(a[-1]), cos(a[-1])); k = x1/-slope[0]
    # a soft curve from the shoulder to the tip, which starts in the direction of the shoulder
    e = y1 + slope[1]*k*.80; bx, by = x1 + slope[0]*k*.45, y1 + slope[1]*k*.45; X = (1 - s)**2*x1 + 2*s*(1 - s)*bx; Y = (1 - s)**2*y1 + 2*s*(1 - s)*by + s*s*e
    x, y = np.concatenate([x, X]), np.concatenate([y, Y])*high/e; right = np.stack([uc + x, spring + y], 1); left = np.stack([uc - x, spring + y], 1)[::-1][1:]; p = np.concatenate([right, left]); return p if z0 is None else np.concatenate([[(uc - h, z0), (uc + h, z0)], p])


def scalloped(line, size, deep, n=5):
    """The curve of an arch (open, right foot to left foot) as a row of hollows of about `size`, their points towards the opening."""
    p = np.asarray(line, float); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); k = max(3, 2*round(l[-1]/size/2) + 1); s = np.linspace(0, l[-1], k*n + 1); q = np.stack([np.interp(s, l, p[:, 0]), np.interp(s, l, p[:, 1])], 1)
    t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; out = np.stack([t[:, 1], -t[:, 0]], 1); f = (np.arange(len(s)) % n)/n; return q + out*(np.sqrt(np.maximum(1 - (2*f - 1)**2, 0))*deep)[:, None]


def offset(line, o):
    """An open line moved to its right side by o, corners on the mitre."""
    p = np.asarray(line, float); t = np.diff(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); a, b = np.concatenate([n[:1], n]), np.concatenate([n, n[-1:]]); v = a + b; return p + o*v/np.maximum((v*b).sum(1), .5)[:, None]


def band(inner, outer, d, mat='HeroStone', col=None, uv=None, flip=False):
    """A flat strip between two lines of the same number of points."""
    a, b = np.asarray(inner, float), np.asarray(outer, float); n = len(a); V = np.concatenate([a, b]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((a + b)/2, axis=0), axis=1))])
    W = V/m.TILE if uv is None else np.concatenate([np.stack([s*uv[0], np.full(n, uv[1])], 1), np.stack([s*uv[0], np.full(n, uv[2])], 1)]); m.put(mat, np.stack([V[:, 0], np.full(2*n, d), V[:, 1]], 1), np.tile([0, 1., 0], (2*n, 1)), m.grid_faces(n, 2), W, tone() if col is None else col)


def soffit(line, d0, d1, mat='HeroStone', col=None, uv=None, steps=1, soft=.7):
    """The underside of an arch: a skin along a line between two depths, looking to the left of the way one walks (into the opening)."""
    p = np.asarray(line, float); n = len(p); D = np.linspace(d0, d1, steps + 1); t = np.diff(p, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; en = np.stack([-t[:, 1], t[:, 0]], 1); a, b = np.concatenate([en[:1], en]), np.concatenate([en, en[-1:]]); round__ = (a*b).sum(1) > soft
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); nn = a + b; nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; V, N, U = [], [], []
    for j in range(steps):
        for i, (dx, dd) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            k = np.arange(n - 1) + dx; V.append(np.stack([p[k, 0], np.full(n - 1, D[j + dd]), p[k, 1]], 1)); q = np.where(round__[k][:, None], nn[k], en); N.append(np.stack([q[:, 0], 0*q[:, 0], q[:, 1]], 1)); U.append(np.stack([s[k], np.full(n - 1, D[j + dd])], 1) if uv is None else np.stack([s[k]*uv[0], np.full(n - 1, uv[1] + (uv[2] - uv[1])*(j + dd)/steps)], 1))
    r = lambda L, w: np.stack(L, 1).reshape(steps, 4, n - 1, w) if 0 else np.stack([np.stack(L[4*j:4*j + 4], 1) for j in range(steps)]).reshape(-1, w)
    m.put(mat, r(V, 3), r(N, 3), m.quads((n - 1)*steps), r(U, 2)/(m.TILE if uv is None else 1), tone(mean=.95) if col is None else col)


# --- small things --------------------------------------------------------------------------------------------------------------------------
def crest(u0, u1, z, d0, d1, unit=.8, high=.95, col=None):
    """Cresting on a wall: round heads on stems, joined by hanging curves, cut from one slab, seen from both sides."""
    n = max(1, round((u1 - u0)/unit)); w = (u1 - u0)/n; top = []
    for i in range(n):
        x = u0 + w*i; c = x + w/2; r = .20*w; hz = z + high - r; neck = .11*w; f = np.radians(np.linspace(-62, 242, 13)); head = np.stack([c + r*np.cos(f), hz + r*np.sin(f)], 1); g = np.linspace(0, 1, 6); low = z + high*.36
        rise = lambda a, b: np.stack([a + (b - a)*np.sin(g*pi/2), low + (hz - r*1.05 - low)*(1 - np.cos(g*pi/2))], 1)
        k = np.linspace(0, 1, 5)[1:-1]; notch = lambda a, b, s: np.stack([a + (b - a)*k, low - np.sin(k*pi)*high*.10], 1)
        left = rise(x + w*.10, c - neck); right = rise(x + w*.90, c + neck)[::-1]; top += [(x, low + high*.07), (x + w*.10, low), *left[1:].tolist(), *head[::-1].tolist(), *right[:-1].tolist(), (x + w*.90, low)]
    top.append((u1, z + high*.43)); carve.plate(np.array([(u1, z), (u0, z)] + top)[::-1], [], d0, d1, bevel=0., tone=tone() if col is None else col, back=True)


def bulb(u, v, z, s=1., n=12, neck=True, **k):
    """A stone finial: a drum, a pear and a point."""
    p = [(.30, 0), (.30, .10), (.20, .16), (.17, .30), (.30, .36), (.34, .52), (.30, .70), (.16, .84), (.12, .90), (.17, .97), (.15, 1.06), (.05, 1.16), (.0, 1.30)]; turn([(r*s, z + h*s) for r, h in p], u, v, n, top=False, soft=.75, **k)


def crescent(u, v, z, high, r=.05, mat='HeroGold', col=(.62, .40, .12), side=0.):
    """A slim spire with three balls and an open crescent on top. side: which way the crescent is turned, radians."""
    c = np.array(col); R = high*.115; s = high - 2.1*R; k = r/.05
    turn([(.07*k, z - .1), (.06*k, z), (.035*k, z + s*.22), (.10*k, z + s*.25), (.13*k, z + s*.29), (.10*k, z + s*.33), (.030*k, z + s*.36), (.026*k, z + s*.55), (.075*k, z + s*.575), (.09*k, z + s*.60), (.075*k, z + s*.625), (.024*k, z + s*.65), (.02*k, z + s*.82), (.055*k, z + s*.845), (.055*k, z + s*.875), (.016*k, z + s*.90), (.012*k, z + s)], u, v, 10, mat=mat, col=c, soft=.6, top=False)
    a = np.radians(np.linspace(-215, 35, 23)); mid = np.array([0, z + s + R*.95]); w = np.sin((a - a[0])/(a[-1] - a[0])*pi)**.8*R*.20 + .004; q = np.stack([R*.86*np.cos(a), mid[1] + R*.86*np.sin(a)], 1)
    L = [(u + x*cos(side), v + x*sin(side), y) for x, y in q]; m.tube(L, w, 8, mat, c)


# --- domes ---------------------------------------------------------------------------------------------------------------------------------
def meridian(pts, n):
    """n + 1 points along a smooth line through (radius, z), evenly spaced on the line."""
    p = np.asarray(pts, float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); s = np.linspace(0, t[-1], 8*n + 1); h = np.diff(t); dl = np.diff(p, axis=0)/h[:, None]; g = np.zeros_like(p); g[1:-1] = (dl[:-1]*h[1:, None] + dl[1:]*h[:-1, None])/(h[1:] + h[:-1])[:, None]; g[0], g[-1] = dl[0]*1.5 - g[1]*.5, dl[-1]*1.5 - g[-2]*.5
    i = np.clip(np.searchsorted(t, s, 'right') - 1, 0, len(h) - 1); f = ((s - t[i])/h[i])[:, None]; H = h[i][:, None]; q = (2*f**3 - 3*f**2 + 1)*p[i] + (f**3 - 2*f**2 + f)*H*g[i] + (3*f**2 - 2*f**3)*p[i + 1] + (f**3 - f**2)*H*g[i + 1]
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); e = np.linspace(0, l[-1], n + 1); return np.stack([np.interp(e, l, q[:, 0]), np.interp(e, l, q[:, 1])], 1)


def ribbed(u, v, line, ribs, rows=30, per=6, rib=.30, high=.16, start=0., panel=None, col=None, narrow=.35, shape=((-1., -.35), (-1., .55), (-.72, 1.), (-.25, 1.12), (.25, 1.12), (.72, 1.), (1., .55), (1., -.35)), mat='HeroStone'):
    """A dome with raised ribs. line: (radius, z) from the foot to the top; rib: half its width at the foot, `narrow` of that at the top. panel(i, U, W) -> (material, uv, colour)
    dresses the field between two ribs (U 0..1 across, W metres up); without it the fields are plain stone."""
    L = meridian(line, rows); R, Z = L.T; s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R), np.diff(Z)))]); g = np.gradient(L, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; nr, nz = g[:, 1], -g[:, 0]; col = tone() if col is None else np.asarray(col)
    for i in range(ribs):
        a = start + tau*np.linspace(i, i + 1, per + 1)/ribs; c = np.stack([np.cos(a), np.sin(a)], 1); U = np.linspace(0, 1, per + 1); V = np.concatenate([c[None]*R[:, None, None] + [u, v], np.broadcast_to(Z[:, None, None], (rows + 1, per + 1, 1))], 2); N = np.concatenate([c[None]*nr[:, None, None], np.broadcast_to(nz[:, None, None], (rows + 1, per + 1, 1))], 2)
        k = (mat, np.stack(np.broadcast_arrays(U[None]*tau/ribs*R[:, None], s[:, None]), 2)/m.TILE, col) if panel is None else panel(i, np.broadcast_to(U[None], (rows + 1, per + 1)), np.broadcast_to(s[:, None], (rows + 1, per + 1)), R)
        m.put(k[0], V.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(per + 1, rows + 1), np.asarray(k[1]).reshape(-1, 2), k[2])
        # the rib over the seam
        a = start + tau*i/ribs; c, t = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)]); w = rib*(narrow + (1 - narrow)*np.clip(R/R.max(), 0, 1)); S = np.array(shape, float); q = []
        for x, h in S: q.append(np.concatenate([c[None]*(R + nr*h*high)[:, None] + t[None]*(x*w)[:, None] + [u, v], (Z + nz*h*high)[:, None]], 1))
        G = np.stack(q, 1); T, B = G[:-1, 1:] - G[:-1, :-1] + G[1:, 1:] - G[1:, :-1], G[1:, :-1] - G[:-1, :-1] + G[1:, 1:] - G[:-1, 1:]; n = np.cross(T, B); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); o = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], 2)
        f = np.repeat(n[:, :, None], 4, 2); W = np.stack(np.broadcast_arrays(np.arange(len(S))[None]*.08, s[:, None]), 2)/m.TILE + _seed.random(2)*3; m.put(mat, o(G).reshape(-1, 3), f.reshape(-1, 3), m.quads(rows*(len(S) - 1)), o(W).reshape(-1, 2), col*(1 + _seed.normal(0, .03)))


def keep_cores(mat='HeroStone'):
    """The core behind turned stone rows (`finestone.spun`) shows through the open joints: tells `mason.bury` to leave it. Call after `mason.gather`."""
    s = m.store[mat]; ids = [i for i, k in enumerate(m.makers) if k.startswith('body < spun')]; s['J'] = s['J'].copy(); s['J'][s['F'][np.isin(s['W'], ids)].ravel()] = True
