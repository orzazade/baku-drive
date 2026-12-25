"""Star patterns cut in stone, as on mosques: the lines are laid out as the masons did it, by stars in a net of polygons, and cut to any outline.

`stars` gives the lines of one repeat, `cells` cuts them to an outline and returns the little fields between them, `carve` lays them as raised straps
round sunk fields (closed, no two faces in one plane), `fret` as a pierced screen with a dark ground far behind. Local axes are those of mason.py."""
import numpy as np
from math import sin, cos, tan, pi, tau, sqrt, radians, hypot
import mason as m

_seed = np.random.default_rng(1914)
_kept = {}


def ngon(c, n, side, turn):
    r = side/2/sin(pi/n); return [(c[0] + r*cos(turn + tau*i/n), c[1] + r*sin(turn + tau*i/n)) for i in range(n)]


def net(kind):
    """The polygons of one repeat (side 1) and its width and height."""
    if kind == 8:                                   # octagons and squares
        w = 1 + sqrt(2); return [ngon((0, 0), 8, 1, pi/8), ngon((w/2, w/2), 4, 1, 0)], (w, w)
    if kind == 12:                                  # twelve sides, squares, hexagons
        a = 3 + sqrt(3); h = a*sqrt(3); P = []; R = 1/2/tan(pi/12)
        for cx, cy in ((0, 0), (a/2, h/2)):
            P.append(ngon((cx, cy), 12, 1, pi/12))
            for k in range(3): t = k*pi/3; P.append(ngon((cx + a/2*cos(t), cy + a/2*sin(t)), 4, 1, t + pi/4))
            for t in (pi/6, pi/2): P.append(ngon((cx + a/sqrt(3)*cos(t), cy + a/sqrt(3)*sin(t)), 6, 1, t + pi/6))
        return P, (a, h)
    if kind == 6: h = sqrt(3); return [ngon((0, 0), 6, 1, pi/6), ngon((h/2, 1.5), 6, 1, pi/6)], (h, 3.)
    raise ValueError(kind)


def stars(kind=8, angle=67.5, reach=None):
    """Lines of one repeat, as pairs of points, and its width and height. From the middle of each side two lines run into the polygon at `angle`;
    reach: polygon sides -> how many sides further on a line meets its partner (2 gives the petals round a star)."""
    P, size = net(kind); L = []; a = radians(angle); reach = reach or {}
    for p in P:
        n = len(p); q = np.array(p); mid = (q + np.roll(q, -1, 0))/2; t = np.roll(q, -1, 0) - q; t /= np.linalg.norm(t, axis=1)[:, None]; k = reach.get(n, 1)
        inn = np.stack([-t[:, 1], t[:, 0]], 1); go = cos(a)*t + sin(a)*inn; back = -cos(a)*t + sin(a)*inn
        for i in range(n):
            j = (i + k) % n; A = np.array([go[i], -back[j]]).T; s = np.linalg.solve(A, mid[j] - mid[i])
            if s[0] > 1e-6: x = mid[i] + go[i]*s[0]; L += [(mid[i], x), (mid[j], x)]
    return np.array(L), size


NETS = {'eight': (8, 67.5, {8: 2}), 'eight plain': (8, 60., None), 'twelve': (12, 72., {12: 4, 6: 1}), 'twelve plain': (12, 60., {12: 2}), 'six': (6, 60., None)}


def faces(points, edges):
    """The fields of a net of lines, each as a list of points against the clock."""
    to = {}
    for a, b in edges:
        if a != b: to.setdefault(a, set()).add(b); to.setdefault(b, set()).add(a)
    loose = [k for k, v in to.items() if len(v) == 1]
    while loose:                                    # lines that end in the open
        k = loose.pop()
        if len(to.get(k, ())) != 1: continue
        j = to.pop(k).pop(); to[j].discard(k)
        if len(to[j]) == 1: loose.append(j)
    P = points; order = {k: sorted(v, key=lambda j: np.arctan2(P[j][1] - P[k][1], P[j][0] - P[k][0])) for k, v in to.items() if v}; at = {k: {j: i for i, j in enumerate(v)} for k, v in order.items()}
    seen, out = set(), []
    for a in order:
        for b in order[a]:
            if (a, b) in seen: continue
            line, i, j = [], a, b
            while (i, j) not in seen: seen.add((i, j)); line.append(i); o = order[j]; i, j = j, o[(at[j][i] - 1) % len(o)]
            q = np.array([P[k] for k in line]); s = .5*(q[:, 0]*np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1)*q[:, 1]).sum()
            if s > 1e-7 and len(line) > 2: out.append(q)
    return out


def straight(q):
    """Without corners that are none."""
    a, b = q - np.roll(q, 1, 0), np.roll(q, -1, 0) - q; keep = np.abs(a[:, 0]*b[:, 1] - a[:, 1]*b[:, 0]) > 1e-4*np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1); return q[keep] if keep.sum() > 2 else q


def within(p, line):
    a = np.asarray(line, float); b = np.roll(a, -1, 0); hit = (a[:, 1] > p[1]) != (b[:, 1] > p[1]); d = np.where(b[:, 1] == a[:, 1], 1, b[:, 1] - a[:, 1]); return ((b[:, 0] - a[:, 0])*(p[1] - a[:, 1])/d + a[:, 0] > p[0])[hit].sum() % 2 == 1


def cells(outline, size, name='eight', middle=None, holes=()):
    """Fields of a pattern inside an outline. size: width of one repeat in metres; middle: where a star stands (else the middle of the outline)."""
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    o = np.asarray(outline, float); lo, hi = o.min(0), o.max(0); c = (lo + hi)/2 if middle is None else np.asarray(middle, float); key = (name, round(size, 5), *np.round((o - c).ravel(), 4), *[tuple(np.round((np.asarray(h) - c).ravel(), 4)) for h in holes])
    if key in _kept: return [q + c for q in _kept[key]]
    L, (w, h) = stars(*NETS[name]); s = size/w; L = L*s; w, h = w*s, h*s; i0, i1, j0, j1 = [int(np.floor(x)) for x in ((lo[0] - c[0])/w - 1, (hi[0] - c[0])/w + 2, (lo[1] - c[1])/h - 1, (hi[1] - c[1])/h + 2)]
    A = np.concatenate([L + np.array([i*w, j*h]) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]); reach = .6*max(w, h)
    A = A[((A.max(1) > lo - c - .01) & (A.min(1) < hi - c + .01)).all(1)]
    q = np.round(A.reshape(-1, 2), 5); P, inv = np.unique(q, axis=0, return_inverse=True); E = inv.reshape(-1, 2); E = E[E[:, 0] != E[:, 1]]; E = np.unique(np.sort(E, 1), axis=0).tolist(); P = P.tolist()
    for r in (o, *[np.asarray(x, float) for x in holes]): k = len(P); P += (r - c).tolist(); E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]
    v, e, _, _, was, _ = delaunay_2d_cdt([Vector(p) for p in P], [tuple(x) for x in E], [], 0, 2e-5); e = [x for x, y in zip(e, was) if len(y)]; V = [tuple(p) for p in v]; out = []
    for f in faces(V, [tuple(x) for x in e]):
        f = straight(f); a = f[0]; k = 0                   # a point surely inside: beside the middle of the longest side
        d = np.roll(f, -1, 0) - f; k = int(np.argmax((d**2).sum(1))); p = f[k] + d[k]/2; l = hypot(*d[k]); p = p + np.array([-d[k][1], d[k][0]])/l*min(.002, l*.02)
        if within(p, o - c) and not any(within(p, np.asarray(x) - c) for x in holes): out.append(f)
    _kept[key] = out; return [q + c for q in out]


def drawn_in(q, w):
    """The field without half a strap on each side, and for each corner of q the corner it goes to. Sides too short for it vanish. None where nothing is left."""
    k = len(q); t = np.roll(q, -1, 0) - q; t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); base = q + n*w; on = list(range(k))
    while len(on) > 2:
        o = np.array(on); b = np.roll(o, 1); cr = t[b, 0]*t[o, 1] - t[b, 1]*t[o, 0]; flat = np.abs(cr) < .04; d = base[o] - base[b]; f = (d[:, 0]*t[o, 1] - d[:, 1]*t[o, 0])/np.where(flat, 1, cr)
        r = np.where(flat[:, None], (base[b] + ((base[o] - base[b])*t[b]).sum(1)[:, None]*t[b] + base[o])/2, base[b] + f[:, None]*t[b]); e = ((np.roll(r, -1, 0) - r)*t[o]).sum(1); i = int(np.argmin(e))
        if e[i] > 1e-4: break
        on.pop(i)
    if len(on) < 3: return None
    x, y = r.T; u, v = q.T; a = .5*(x*np.roll(y, -1) - np.roll(x, -1)*y).sum(); full = .5*(u*np.roll(v, -1) - np.roll(u, -1)*v).sum(); far = np.abs(r - np.clip(r, q.min(0), q.max(0))).max()
    return (r, np.searchsorted(o, np.arange(k)) % len(o)) if .05*full < a < full and far < 1e-6 else None


def carve(C, d=0., strap=.035, deep=.035, mat='HeroStone', tone=None, slope=.25, floor=True, dark=.72, even=.03, uv0=None, knob=0.):
    """Straps with their tops at d round fields sunk by `deep`. slope: how far the sides of a strap lean, against the depth. floor=False leaves the fields open
    (a pierced screen: put something dark behind). knob: share of the larger fields that get a small raised pyramid."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    if not C: return
    V, N, F, K, n = [], [], [], [], 0; tone = m.trim(1)[0] if tone is None else np.asarray(tone, float)
    def face(p, nn, f, shade):
        nonlocal n
        V.append(p); N.append(np.broadcast_to(nn, p.shape)); F.append(np.asarray(f, np.int64) + n); K.append(np.full(len(p), shade)); n += len(p)
    for q in C:
        k = len(q); shade = 1 + _seed.normal(0, even); r = None; w = strap/2
        while r is None and w > strap*.12: r = drawn_in(q, w); w *= .6
        P3 = lambda a, h: np.stack([a[:, 0], np.full(len(a), h), a[:, 1]], 1); i = np.arange(k); j = (i + 1) % k
        if r is None: face(P3(q, d), (0, 1., 0), tessellate_polygon([[Vector((*p, 0)) for p in q]]), shade); continue
        r, to = r; f = np.concatenate([np.stack([i, j, k + to[j]], 1), np.stack([i, k + to[j], k + to[i]], 1)]); face(np.concatenate([P3(q, d), P3(r, d)]), (0, 1., 0), f[f[:, 1] != f[:, 2]], shade)
        k = len(r); i = np.arange(k); j = (i + 1) % k; s = drawn_in(r, deep*slope); s = r if s is None or len(s[0]) < k else s[0]; t = np.roll(r, -1, 0) - r; t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; nn = np.stack([-t[:, 1], np.full(k, slope), t[:, 0]], 1); a, b = P3(r, d), P3(s, d - deep)
        face(np.stack([a, a[j], b[j], b], 1).reshape(-1, 3), np.repeat(nn, 4, 0), m.quads(k), shade*(1 + dark)/2)
        if not floor: continue
        c = s.mean(0); size = np.abs(np.cross(s - c, np.roll(s, -1, 0) - c)).sum()/2 if s.shape[1] == 3 else .5*abs((s[:, 0]*np.roll(s[:, 1], -1) - np.roll(s[:, 0], -1)*s[:, 1]).sum())
        if knob and size > knob and within(c, s):
            top = np.concatenate([P3(s, d - deep), [[c[0], d - deep*.45, c[1]]]])[np.stack([i, j, np.full(k, k)], 1)]; g = np.cross(top[:, 1] - top[:, 0], top[:, 2] - top[:, 0]); g *= np.sign(g[:, 1:2] + 1e-12); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
            face(top.reshape(-1, 3), np.repeat(g, 3, 0), np.arange(3*k).reshape(-1, 3), shade*dark*1.1)
        else: face(b, (0, 1., 0), tessellate_polygon([[Vector((*p, 0)) for p in s]]), shade*dark)
    V = np.concatenate(V); uv = (V[:, [0, 2]] + (_seed.random(2)*5 if uv0 is None else uv0))/m.TILE; m.put(mat, V, np.concatenate(N), np.concatenate(F), uv, np.concatenate(K)[:, None]*tone)


def fret(outline, size, name='eight', d0=0., d1=.1, strap=.05, tone=None, mat='HeroStone', both=True, slope=.12, middle=None, holes=()):
    """A pierced screen between d0 and d1, carved on both sides, open between its straps."""
    C = cells(outline, size, name, middle, holes); mid = (d0 + d1)/2; carve(C, d1, strap, d1 - (mid if both else d0), mat, tone, slope, floor=False)
    if not both: return
    s = m.here[-1]; o, u, d = s
    m.here.append((o + 2*mid*d, u, -d))             # the same seen from behind; `put` turns the triangles
    try: carve(C, d1, strap, d1 - mid, mat, tone, slope, floor=False)
    finally: m.here.pop()
