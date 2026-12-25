"""Thin stone, metal or glass plates hung with open joints on faces that lean, taper or bend, and the plain closed bodies behind them.

All in the building's own metres: x to the right of the front, y to the back, z up (no local frames as in mason.py). `set_origin` moves everything.
`plates` takes any number of flat faces with three or more corners and makes each a plate: drawn in by half the joint, a small worn edge, sides that go back into the body.
`body` is a closed prism over any outline, also a hollow one; `grid` cuts a face into rows and columns and clips them to a convex outline. An example is `heydar-palace/`."""
import numpy as np
import mason as m

ORIGIN = np.zeros(3); TILE = 2.2
dice = np.random.default_rng(1972)


def set_origin(x=0., y=0., z=0.): ORIGIN[:] = (x, y, z)


def reseed(n):
    global dice
    dice = np.random.default_rng(n)


def put(mat, P, N, F, UV, C, joint=False):
    P = np.asarray(P, float) + ORIGIN; N = np.asarray(N, float)
    m.put(mat, P*[1, -1, 1], N*[1, -1, 1], F, UV, C, joint)


def flat_uv(P, N, tile=None):
    """Metres on the face, seen straight on, over the size of one picture."""
    N = np.broadcast_to(N, P.shape); a = np.abs(N); up = a[..., 2] > .75; side = ~up & (a[..., 0] > a[..., 1])
    lean = np.sqrt(np.maximum(1 - N[..., 2]**2, .05))
    u = np.where(side, P[..., 1], P[..., 0]); v = np.where(up, P[..., 1], P[..., 2]/lean); return np.stack([u, v], -1)/(tile or TILE)


def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def plates(Q, tone, mat='HeroStone', gap=.008, bevel=.005, thick=.03, tile=None, uv=None, tilt=0., shift=True, look=None):
    """Q: list of (k, 3) outlines, against the clock seen from outside. tone: one colour or one for each. uv: P -> picture coordinates, instead of metres on the face."""
    tone = np.broadcast_to(np.asarray(tone, float), (len(Q), 3)); by = {}
    for i, q in enumerate(Q): by.setdefault(len(q), []).append(i)
    for k, idx in sorted(by.items()):
        p = np.array([Q[i] for i in idx], float); n = len(p); t = tone[idx]
        N = np.zeros((n, 3))
        for j in range(1, k - 1): N += np.cross(p[:, j] - p[:, 0], p[:, j + 1] - p[:, 0])
        ok = np.linalg.norm(N, axis=1) > 2e-4; p, N, t = p[ok], unit(N[ok]), t[ok]; n = len(p)
        if not n: continue
        e = unit(np.roll(p, -1, 1) - p); into = np.cross(N[:, None], e); before = np.roll(into, 1, 1); d = 1 + (into*before).sum(-1, keepdims=True); mit = (into + before)/np.maximum(d, .35)
        small = np.linalg.norm(np.roll(p, -1, 1) - p, axis=2).min(1); g = np.minimum(gap/2, small*.2)[:, None, None]; b = np.minimum(bevel, small*.15)[:, None, None]
        if tilt: p = p + N[:, None]*dice.normal(0, tilt, (n, 1, 1)) + N[:, None]*((p - p.mean(1, keepdims=True))@np.array([1., .3, .2]))[..., None]*dice.normal(0, tilt, (n, 1, 1))
        a = p + mit*g; f = a + mit*b; c = a - N[:, None]*b; s = a - N[:, None]*thick; M = np.repeat(N[:, None], k, 1); w = -into
        off = dice.random((n, 1, 2))*5 if shift and uv is None else 0.
        U = (lambda P, NN: uv(P)) if uv else (lambda P, NN: flat_uv(P, NN, tile) + off)
        col = lambda c_: np.repeat(np.repeat(t[:, None], c_, 1).reshape(n, c_, 3), 1, 0).reshape(-1, 3)
        F = np.array([[0, j, j + 1] for j in range(1, k - 1)]); put(mat, f.reshape(-1, 3), M.reshape(-1, 3), (F[None] + np.arange(n)[:, None, None]*k).reshape(-1, 3), U(f, M).reshape(-1, 2), col(k))
        r = lambda x: np.roll(x, -1, 1)
        for lo, hi, nn in (((c, f, unit(w + N[:, None])),) if bevel else ()) + ((s, c if bevel else f, w),):
            V = np.stack([lo, r(lo), r(hi), hi], 2); NN = np.repeat(nn[:, :, None], 4, 2); put(mat, V.reshape(-1, 3), NN.reshape(-1, 3), m.quads(n*k), U(V.reshape(n, -1, 3), np.repeat(M[:, :1], 4*k, 1)).reshape(-1, 2), col(4*k))


def ears(p):
    """Triangles of any simple outline."""
    p = np.asarray(p, float); idx = list(range(len(p))); out = []
    cr = lambda a, b, c: (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
    if sum(p[i - 1][0]*p[i][1] - p[i][0]*p[i - 1][1] for i in range(len(p))) < 0: idx.reverse()
    while len(idx) > 3:
        for i in range(len(idx)):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if cr(p[a], p[b], p[c]) <= 1e-9: continue
            if any(min(cr(p[a], p[b], p[q]), cr(p[b], p[c], p[q]), cr(p[c], p[a], p[q])) > -1e-9 for q in idx if q not in (a, b, c)): continue
            out.append((a, b, c)); idx.pop(i); break
        else: idx.pop(0)
    out.append(tuple(idx)); return np.array(out)


def body(line, at, t0=0., t1=1., tone=(.3, .3, .3), mat='HeroStone', tile=None, caps=(True, True)):
    """A closed prism. line: (a, b) corners; at(a, b, t) -> (x, y, z), t from t0 to t1. at may taper."""
    p = np.asarray(line, float); k = len(p); lo, hi = (np.array([at(a, b, t) for a, b in p], float) for t in (t0, t1)); T = ears(p); mid = (lo.mean(0) + hi.mean(0))/2
    def face(P, n): put(mat, P, np.tile(n, (len(P), 1)), [[0, j, j + 1] for j in range(1, len(P) - 1)], flat_uv(P, n, tile), tone)
    for L, O, on in ((lo, hi, caps[0]), (hi, lo, caps[1])):
        if not on: continue
        n = np.cross(L[T[0][1]] - L[T[0][0]], L[T[0][2]] - L[T[0][0]]); n = n/np.linalg.norm(n); n = n if n@(L - O).mean(0) > 0 else -n
        put(mat, L, np.tile(n, (k, 1)), T, flat_uv(L, n, tile), tone)
    s = 1. if sum(p[i - 1][0]*p[i][1] - p[i][0]*p[i - 1][1] for i in range(k)) > 0 else -1.
    for i in range(k):
        j = (i + 1) % k; q = np.array([lo[i], lo[j], hi[j], hi[i]]); n = np.cross(q[1] - q[0], q[2] - q[1])
        if np.linalg.norm(n) < 1e-9: continue
        n = n/np.linalg.norm(n); c = (p[i] + p[j])/2; o = np.array([p[j][1] - p[i][1], p[i][0] - p[j][0]])*s*1e-3; tm = (t0 + t1)/2      # a hair outside in the outline tells which side is out
        if n@(np.array(at(*(c + o), tm), float) - np.array(at(*c, tm), float)) < 0: n = -n
        face(q, n)


def clip(poly, other):
    """What of a convex outline lies in another convex outline, both against the clock."""
    out = [np.asarray(q, float) for q in poly]
    for i in range(len(other)):
        a, b = np.asarray(other[i], float), np.asarray(other[(i + 1) % len(other)], float); d = b - a; side = [d[0]*(q[1] - a[1]) - d[1]*(q[0] - a[0]) for q in out]; new = []
        for j in range(len(out)):
            p, q, s, t = out[j - 1], out[j], side[j - 1], side[j]
            if (s >= -1e-9) != (t >= -1e-9): new.append(p + (q - p)*s/(s - t))
            if t >= -1e-9: new.append(q)
        out = new
        if len(out) < 3: return []
    keep = [q for i, q in enumerate(out) if np.linalg.norm(q - out[i - 1]) > 1e-4]; return keep if len(keep) > 2 else []


def grid(us, vs, at, inside=None, bond=0.):
    """Fields between the lines us and vs, clipped to a convex outline, as corners in space. bond: how far every second row is shifted, in parts of a field."""
    us, vs = np.asarray(us, float), np.asarray(vs, float); out = []
    for j, (v0, v1) in enumerate(zip(vs[:-1], vs[1:])):
        s = us if not (bond and j % 2) else np.concatenate([[us[0]], (us[:-1] + bond*np.diff(us)), [us[-1]]])
        for a, b in zip(s[:-1], s[1:]):
            q = [(a, v0), (b, v0), (b, v1), (a, v1)]; q = clip(q, inside) if inside else q
            if len(q) > 2: out.append(np.array([at(*p) for p in q], float))
    return out


def lines(a, b, step): return np.linspace(a, b, max(1, round(abs(b - a)/step)) + 1)


def box(x0, x1, y0, y1, z0, z1, tone, mat='HeroStone', bevel=.012):
    """A closed box that stands straight."""
    boxes([((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)], [(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))], tone, mat, bevel)


def boxes(c, size, tone, mat='HeroStone', bevel=.012, turn=None):
    c = (np.atleast_2d(np.asarray(c, float)) + ORIGIN)*[1, -1, 1]; m.boxes(c, size, mat=mat, tone=np.asarray(tone, float), bevel=bevel, turn=None if turn is None else -np.asarray(turn))


def beam(a, b, wide, high, tone, mat='HeroMetal', up=(0, 0, 1)):
    """A straight square bar from a to b, closed. wide: across, high: along `up`."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = unit(b - a); s = unit(np.cross(t, up)); h = np.cross(s, t); r = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; A, B = ([o + s*x*wide/2 + h*y*high/2 for x, y in r] for o in (a, b)); V, N = [], []
    for i in range(4): j = (i + 1) % 4; V += [A[i], A[j], B[j], B[i]]; N += [(-h, s, h, -s)[i]]*4
    V += A + B; N += [-t]*4 + [t]*4; put(mat, V, N, m.quads(6), np.zeros((24, 2)), tone)


def beams(A, B, wide, high, tone, mat='HeroMetal', up=(0, 0, 1)):
    for a, b in zip(A, B): beam(a, b, wide, high, tone, mat, up)


def sheet(P, tone, mat, uv, out):
    """A smooth surface through a grid of points (rows, columns, 3); out: a direction that looks away from the body."""
    P = np.asarray(P, float); r, c = P.shape[:2]; N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); N = np.where((N@np.asarray(out, float))[..., None] < 0, -N, N)
    put(mat, P.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(c, r), np.asarray(uv, float).reshape(-1, 2), tone)


# ---------------------------------------------------------------------------------------------------------------- plain fat capitals that stand on a roof
def _arc(cx, cy, rx, ry, a, b, n=13): t = np.radians(np.linspace(a, b, n)); return list(zip(cx + rx*np.cos(t), cy + ry*np.sin(t)))
_I = [(0, 0), (.17, 0), (.17, 1), (0, 1)]; _bar = lambda a, b, y, h=.16: [(a, y - h/2), (b, y - h/2), (b, y + h/2), (a, y + h/2)]
# letter: (width, solid pieces, lines .17 thick), 1 high
FAT = {'H': (.74, [_I, [(x + .57, y) for x, y in _I], _bar(.1, .64, .51)], []), 'E': (.62, [_I, _bar(.1, .62, .92), _bar(.1, .57, .51), _bar(.1, .62, .08)], []), 'L': (.60, [_I, _bar(.1, .60, .08)], []), 'I': (.17, [_I], []),
       'İ': (.17, [_I, [(0, 1.09), (.17, 1.09), (.17, 1.26), (0, 1.26)]], []), 'Y': (.74, [[(0, 1), (.20, 1), (.37, .63), (.54, 1), (.74, 1), (.455, .41), (.455, 0), (.285, 0), (.285, .41)]], []),
       'V': (.74, [[(0, 1), (.19, 1), (.37, .27), (.55, 1), (.74, 1), (.47, 0), (.27, 0)]], []), 'A': (.76, [[(0, 0), (.18, 0), (.38, .76), (.58, 0), (.76, 0), (.48, 1), (.28, 1)], _bar(.14, .62, .27, .15)], []),
       'R': (.74, [_I, [(.30, .50), (.49, .47), (.74, 0), (.54, 0)]], [[(.1, .915), (.38, .915)] + _arc(.40, .685, .23, .23, 85, -85) + [(.38, .455), (.1, .455)]]), 'D': (.73, [_I], [[(.1, .915), (.27, .915)] + _arc(.30, .5, .345, .415, 85, -85) + [(.27, .085), (.1, .085)]]),
       'S': (.68, [], [_arc(.335, .705, .245, .21, 22, 262) + _arc(.345, .29, .25, .205, 80, -155)]), 'Ə': (.76, [_bar(.03, .66, .5, .15)], [_arc(.38, .5, .295, .415, 184, 512, 25)])}


def capitals(text, x, z, y, high, deep, tone, mat, long=None, space=.13):
    """Block letters without feet, cut from thick plate, that stand at (x, z) with their face at y. long: how long the word shall be."""
    full = sum(FAT[k][0] for k in text) + space*(len(text) - 1); w = long/(full*high) if long else 1.; at = 0.
    for k in text:
        wide, solid, bent = FAT[k]; P = [np.array(p, float) for p in solid]
        for q in bent:
            q = np.array(q, float); t = unit(np.gradient(q, axis=0)); n = np.stack([-t[:, 1], t[:, 0]], 1)*.085; P.append(np.concatenate([q + n, (q - n)[::-1]]))
        for i, p in enumerate(P): body([(x + (at + u)*high*w, z + v*high) for u, v in p], lambda a, b, t: (a, t, b), y + .006*i, y + deep - .006*i, tone, mat)
        at += wide + space
