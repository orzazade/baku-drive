"""Cut stones with worn edges on any surface: round an arch, under a vault, on the sides of a box. And figures carved in relief.

A surface is a function S(u, v, d) -> points: u and v in metres along it, d out of it. A cell is one stone: a grid of (u, v), rows and columns, so
its sides may follow a curve. `stones` gives each its own shade, lumps, chipped edges and sides that reach back behind the mortar (`sheet`)."""
import numpy as np
from math import hypot
import mason, relief
from relief import noise2

TILE = relief.TILE


# --- surfaces ---------------------------------------------------------------------------------------------------------------------------------
def front(y): return lambda u, v, d: np.stack([u, y - d, v], -1)                  # looks to -y; u = x, v = z
def back(y): return lambda u, v, d: np.stack([u, y + d, v], -1)                    # looks to +y
def side(x, way): return lambda u, v, d: np.stack([x + way*d, u, v], -1)           # looks to +x or -x; u = y
def soffit(line, y0):
    """The underside of an arch or vault drawn from `line` (x, z), left foot over the top to the right foot. u runs along it, v = metres behind y0."""
    p = np.asarray(line, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.gradient(p, s, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1)
    def S(u, v, d): c = lambda a: np.interp(u, s, a); return np.stack([c(p[:, 0]) + c(n[:, 0])*d, y0 + v, c(p[:, 1]) + c(n[:, 1])*d], -1)
    S.length = float(s[-1]); return S


class Arch:
    """A pointed arch of two circles. c: middle; half: half its width; spring: where it starts to bend; rise: from there to the point.
    low > 0 puts the middles of the circles below the spring: a flatter arch with a bend at its shoulders."""
    def __init__(self, c, half, spring, rise, low=0.): self.c, self.half, self.spring, self.rise, self.low = c, half, spring, rise, low; self.a = (rise*rise + 2*rise*low - half*half)/(2*half); self.R = hypot(half + self.a, low)
    def wide(self, z, grow=0.):
        """Half the width at height z."""
        h = np.maximum(np.asarray(z, float) - self.spring, 0) + self.low; return np.maximum(np.sqrt(np.maximum((self.R + grow)**2 - h*h, 0)) - self.a, 0)
    def high(self, x, grow=0.):
        """Height over the spot x, measured from the middle."""
        return self.spring - self.low + np.sqrt(np.maximum((self.R + grow)**2 - (np.abs(x) + self.a)**2, 0))
    def line(self, z0, n=48, grow=0.):
        w = float(self.wide(self.spring, grow)); x = w*np.cos(np.linspace(0, np.pi/2, n)); z = self.high(x, grow); z[0] = self.spring; right = np.stack([x, z], 1); right = np.concatenate([[[w, z0]], right]); left = right*[-1, 1]; return np.concatenate([left[:-1], right[::-1]]) + [self.c, 0]


# --- cells --------------------------------------------------------------------------------------------------------------------------------------
def cell(u0, u1, v0, v1, n):
    """A plain stone. n: (rows, columns). The sides may be arrays, one number for each row or column."""
    t, s = np.linspace(0, 1, n[1])[None], np.linspace(0, 1, n[0])[:, None]; r = lambda a: np.asarray(a, float).reshape(-1, 1) if np.ndim(a) else a; c = lambda a: np.asarray(a, float).reshape(1, -1) if np.ndim(a) else a
    return np.stack(np.broadcast_arrays(r(u0) + (r(u1) - r(u0))*t, c(v0) + (c(v1) - c(v0))*s), -1)
def cuts(a, b, lo, hi, rng, before=()):
    """Upright joints between a and b, not over those of the course before."""
    best = None
    for _ in range(5):
        c = [a]
        while c[-1] < b: c.append(c[-1] + rng.uniform(lo, hi))
        c = np.array(c); c = a + (c - a)*(b - a)/(c[-1] - a); s = np.abs(c[1:-1, None] - np.asarray(before)[None]).min(1).mean() if len(c) > 2 and len(before) else 1.
        if best is None or s > best[0]: best = (s, c)
    return best[1]
def rows(a, b, h, rng, even=.10): n = max(1, round((b - a)/h)); w = np.clip(rng.normal(1, even, n), .75, 1.3); return a + (b - a)*np.concatenate([[0], np.cumsum(w)/w.sum()])
def trimmed(arch, way, xa, xb, za, zb, n, grow):
    """The stone xa..xb (from the middle outwards) less what lies inside the arch; None if nothing is left."""
    w = lambda z: float(arch.wide(z, grow)); lo, hi = w(za), w(zb); s = lambda x: arch.c + way*np.asarray(x)
    if lo <= xa + 1e-6: return cell(s(xa), s(xb), za, zb, n)
    if hi >= xb - .03: return None
    if hi <= xa:                                    # the arch cuts its foot
        x = np.linspace(xa, xb, 60); x0 = x[np.argmax(arch.high(x, grow) < zb - .025)]; x = np.linspace(x0, xb, n[1]); return cell(s(x0), s(xb), np.maximum(np.where(x < lo, arch.high(x, grow), za), za), zb, n)
    z = np.linspace(za, zb, 60); z0 = z[np.argmax(arch.wide(z, grow) < xb - .025)]; z = np.linspace(z0, zb, n[0]); return cell(s(np.maximum(arch.wide(z, grow), xa)), s(xb), z0, zb, n)
def round_arch(arch, half, zs, n, rng, length=(.3, .7), ring=.28, stone=.27, off=0.):
    """The cells of a flat wall `half` wide on both sides of an arch, with the wedge stones round it. off: middle of the wall beside that of the arch."""
    out, before = [], []; g = ring or 0.; top = float(arch.high(0., g))
    for za, zb in zip(zs[:-1], zs[1:]):
        if za >= top - .02: c = cuts(arch.c + off - half, arch.c + off + half, *length, rng, before); before = c; out += [cell(a, b, za, zb, n) for a, b in zip(c[:-1], c[1:])]; continue
        inner = arch.wide(za, g) if za >= arch.spring - .01 else arch.half; now = []
        for way in (-1, 1):
            c = cuts(0. if zb > arch.spring + 1e-6 else inner, half + way*off, *length, rng, [way*(b - arch.c) for b in before]); now += list(arch.c + way*c)
            for a, b in zip(c[:-1], c[1:]):
                q = trimmed(arch, way, a, b, za, zb, n, g) if za >= arch.spring - .01 else cell(arch.c + way*a, arch.c + way*b, za, zb, n)
                if q is not None: out.append(q)
        before = now
    if ring:
        x, z = arch.line(arch.spring, 60)[1:-1].T; k = 59; x, z = x - arch.c, z                                 # the wedge stones, both halves from the foot to the point
        t0, t1 = np.arctan2(arch.low, arch.half + arch.a), np.arctan2(arch.rise + arch.low, arch.a); m = max(3, round(arch.R*(t1 - t0)/stone)); t = np.linspace(t0, t1, m + 1)
        for way in (-1, 1):
            for a, b in zip(t[:-1], t[1:]):
                q = np.linspace(a, b, n[1]); r = np.linspace(arch.R, arch.R + ring, n[0])[:, None]; X = np.maximum(r*np.cos(q) - arch.a, 0.); out.append(np.stack([arch.c + way*X, arch.spring - arch.low + r*np.sin(q)], -1))
    return np.array(out)
def behind(arch, half, z0, z1, off=0., n=60, cols=2):
    """The same wall in few large cells, for the mortar. cols: more on a round wall."""
    top = float(arch.high(0.)); z = np.concatenate([[z0], np.linspace(arch.spring, arch.spring + arch.rise*.9, n//2), np.linspace(arch.spring + arch.rise*.9, top, n//2 + 1)[1:]]); w = np.where(z <= arch.spring, arch.half, arch.wide(z)); w[-1] = 0.
    t = np.linspace(0, 1, cols)[None]; return [np.stack([(arch.c + way*w)[:, None]*(1 - t) + (arch.c + off + way*half)*t, np.repeat(z[:, None], cols, 1)], -1) for way in (-1, 1)] + [cell(arch.c + off - half, arch.c + off + half, top, z1, (2, 2*cols - 1 if cols > 2 else 2))]


# --- laying -------------------------------------------------------------------------------------------------------------------------------------
def stones(S, G, tone, mat='HeroDressed', d=0., deep=.05, gap=.004, lump=.004, worn=.007, chip=.003, rng=None, who='ashlar', side=.55):
    """Lays the cells G (all with as many rows and columns) on the surface S. tone: one for each stone; d: how far each stands out."""
    G = np.array(G, float); m, nr, nc = G.shape[:3]; rng = rng or np.random.default_rng(m); d = np.broadcast_to(np.asarray(d, float), (m,)); tone = np.broadcast_to(np.asarray(tone, float), (m, 3)); H = G.copy()
    def pull(e, i, n):          # an edge moves in by the joint and what has chipped off
        w = i - e; l = np.linalg.norm(w, axis=-1); far = gap + chip*np.abs(rng.normal(0, 1, (m, n))).clip(0, 2.2); return w/np.maximum(l, 1e-6)[..., None]*np.minimum(far, .3*l)[..., None]
    H[:, :, 0] += pull(G[:, :, 0], G[:, :, 1], nr); H[:, :, -1] += pull(G[:, :, -1], G[:, :, -2], nr); H[:, 0] += pull(G[:, 0], G[:, 1], nc); H[:, -1] += pull(G[:, -1], G[:, -2], nc)
    off = rng.random((m, 2))*40; x, y = H[..., 0] + off[:, 0, None, None], H[..., 1] + off[:, 1, None, None]; e = lambda v: np.asarray(v)[:, None, None]
    rim = np.zeros((nr, nc)); rim[[0, -1]] += 1; rim[:, [0, -1]] += 1; D = e(d) + lump*(1.6*(noise2(x, y, .19, 1) - .5) + 1.1*(noise2(x, y, .07, 2) - .5)) - worn*rim[None]*(.5 + .8*noise2(x, y, .08, 4))
    pad = lambda a: np.pad(a, ((0, 0), (1, 1), (1, 1)) + ((0, 0),)*(a.ndim - 3), 'edge'); face = pad(D); D = face.copy(); D[:, [0, -1]] = -deep; D[:, :, [0, -1]] = -deep; H = pad(H); P = S(H[..., 0], H[..., 1], D)
    nr, nc = nr + 2, nc + 2; f = mason.grid_faces(nc, nr); i = (nr//2)*nc + nc//2; Q = P.reshape(m, -1, 3); g = np.cross(Q[:, i + 1] - Q[:, i], Q[:, i + nc] - Q[:, i]); up = S(H[:, nr//2, nc//2, 0], H[:, nr//2, nc//2, 1], D[:, nr//2, nc//2] + .01) - Q[:, i]; wrong = (g*up).sum(1) < 0
    F = f[None] + np.arange(m)[:, None, None]*nr*nc; F = np.where(wrong[:, None, None], F[:, :, ::-1], F).reshape(-1, 3); edge = np.zeros((nr, nc), bool); edge[[0, -1]] = edge[:, [0, -1]] = True; w = np.where(edge.ravel()[f].any(1), .04, 1.)
    away = face - D; uv = H - H[:, :1, :1] + np.stack([away*np.sign(np.arange(nc) - nc/2)[None, None], away*np.sign(np.arange(nr) - nr/2)[None, :, None]], -1); uv = uv*rng.choice([-1., 1.], (m, 1, 1, 2)) + rng.random((m, 1, 1, 2))*30
    C = tone[:, None, None]*np.where(edge, side, 1.)[None, :, :, None]; V = P.reshape(-1, 3); relief.add(mat, V, relief.face_normals(V, F, np.tile(w, m)), F, uv.reshape(-1, 2)/TILE, np.broadcast_to(C, P.shape).reshape(-1, 3), who=who)


def sheet(S, cells, tone, mat='HeroStone', d=-.026, who='mortar'):
    """The mortar behind the stones."""
    for g in cells:
        nr, nc = g.shape[:2]; P = S(g[..., 0], g[..., 1], np.full((nr, nc), d)).reshape(-1, 3); F = mason.grid_faces(nc, nr); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ok = np.linalg.norm(n, axis=1) > 1e-9; F, n = F[ok], n[ok]
        up = S(g[..., 0], g[..., 1], np.full((nr, nc), d + .01)).reshape(-1, 3) - P; bad = (n*up[F[:, 0]]).sum(1) < 0; F[bad] = F[bad][:, ::-1]; relief.add(mat, P, relief.face_normals(P, F), F, g.reshape(-1, 2)/TILE, tone, joint=True, who=who)


def carved(S, u0, u1, v0, v1, height, tone, step=.012, mat='HeroDressed', d=0., deep=.05, dark=.22, rng=None, who='carving'):
    """A slab with a figure in relief. height(u, v) -> metres above the slab, u and v from its middle. Dirt lies beside what stands out."""
    nc, nr = max(4, round((u1 - u0)/step)), max(4, round((v1 - v0)/step)); g = cell(u0 + .003, u1 - .003, v0 + .003, v1 - .003, (nr, nc)); h = height(g[..., 0] - (u0 + u1)/2, g[..., 1] - (v0 + v1)/2); h = h + .0022*(noise2(g[..., 0] + 7, g[..., 1], .05, 3) - .5)
    D = np.pad(d + h, 1, constant_values=-deep); G = np.pad(g, ((1, 1), (1, 1), (0, 0)), 'edge'); P = S(G[..., 0], G[..., 1], D); nr, nc = nr + 2, nc + 2; F = mason.grid_faces(nc, nr); Q = P.reshape(-1, 3); i = (nr//2)*nc + nc//2; up = S(G[nr//2, nc//2, 0], G[nr//2, nc//2, 1], D[nr//2, nc//2] + .01) - Q[i]
    if np.cross(Q[i + 1] - Q[i], Q[i + nc] - Q[i])@up < 0: F = F[:, ::-1]
    near = sum(np.roll(h, s, (0, 1)) for s in ((2, 0), (-2, 0), (0, 2), (0, -2)))/4 - h; low = np.pad(np.clip(near/.006, 0, 1), 1, 'edge'); off = (rng or np.random.default_rng(3)).random(2)*30
    relief.add(mat, Q, relief.face_normals(Q, F), F, (G.reshape(-1, 2) + off)/TILE, np.asarray(tone)*(1 - dark*low.reshape(-1, 1)), who=who)


def limbs(parts, high=.03, soft=.012, flat=.6, groove=0.):
    """A height for `carved` from round limbs with a groove along their outline. parts: (u0, v0, r0, u1, v1, r1), each a thick line that may taper."""
    def f(u, v):
        h = np.zeros(np.shape(u)); away = np.full(np.shape(u), 9.)
        for a, b, r, c, e, s in parts: t = np.clip(((u - a)*(c - a) + (v - b)*(e - b))/max((c - a)**2 + (e - b)**2, 1e-9), 0, 1); q = np.hypot(u - a - t*(c - a), v - b - t*(e - b)); w = r + (s - r)*t; x = np.clip((w - q)/soft, 0, 1); body = np.sqrt(np.clip(1 - (q/np.maximum(w, 1e-6))**2, 0, 1)); h = np.maximum(h, high*x*(flat + (1 - flat)*body)); away = np.minimum(away, q - w)
        return h - groove*np.exp(-((away - .008)/.009)**2)*(away > 0)
    return f
def polyline(pts, r): return [(a[0], a[1], r, b[0], b[1], r) for a, b in zip(pts[:-1], pts[1:])]


def writing(wide, high, lines, rng, r=.0085):
    """Strokes that look like carved Arabic script: tall uprights, bowls that swing below the line, dots. It says nothing."""
    out = []; H = high/lines
    for k in range(lines):
        base = high/2 - H*(k + 1) + H*.30; x = -wide/2 + .03; tall = H*.56
        while x < wide/2 - .05:
            kind = rng.integers(0, 6); w = rng.uniform(.35, .75)*H
            if kind < 2: out += polyline([(x, base), (x + rng.uniform(-.01, .01), base + tall*rng.uniform(.8, 1.05))], r); w = .22*H
            elif kind == 2: t = np.linspace(np.pi, 2*np.pi, 7); out += polyline([(x + w/2 + w/2*np.cos(q), base + .02*H + .24*H*np.sin(q)) for q in t], r); out += polyline([(x + w, base), (x + w, base + tall*.5)], r)
            elif kind == 3: t = np.linspace(0, 2*np.pi, 8); out += polyline([(x + w*.3 + w*.28*np.cos(q), base + .14*H + .13*H*np.sin(q)) for q in t], r*.9); out += polyline([(x, base), (x + w, base)], r)
            elif kind == 4: out += polyline([(x, base), (x + w, base), (x + w*1.1, base + tall*.95)], r) + polyline([(x + w*.5, base), (x + w*.45, base + tall*.42)], r)
            else: out += polyline([(x, base + tall*.45), (x + w*.5, base + tall*.62), (x + w, base + tall*.30), (x + w*.4, base)], r)
            if rng.random() < .45: q = x + w*.5, base + rng.choice([-.20, .72])*H*.8; out.append((*q, r*1.15, *q, r*1.15))
            x += w + rng.uniform(.05, .14)*H
    keep = [p for p in out if all(abs(p[i]) < wide/2 - .012 for i in (0, 3)) and all(abs(p[i]) < high/2 - .008 for i in (1, 4))]; return limbs(keep, .010, .006, .75)
