"""For the stations after Nizami, each in a folder of its own: the builder of its file, floors with stripes in any direction, walls and stairs. Where everything stands is written with laying.py.

A station's folder has build.py (calls `build`), its own pieces, <name>_station.py (a `Station` of laying.py), check.py (calls metro/check.py) and its pieces.json and station.json.
Its .glb holds only its own pieces; the shared ones come from Metro.glb by their names."""
import os, sys, json, time, hashlib, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(HERE, '..', 'kit')) if p not in sys.path]
import numpy as np
from math import cos, sin, tau, pi, sqrt


# ---- the file
def build(home, name, modules, group):
    """Makes <name>.glb from PIECES of the modules; the options are those of metro/build.py."""
    import glb, core
    _, o = glb.options(sys.argv); out = o['out']; t0 = time.time(); only = set(o['only'].split(',')) if 'only' in o else None; made, table = [], []; R = lambda a: [round(float(x), 3) + 0. for x in a]
    for m in modules:
        for k, maker in m.PIECES.items():
            if only and k not in only: continue
            p = maker(); assert p.name == k, k; S = p.done(); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); made.append((k, S))
            table.append(dict(name=k, group=group, what=p.what, size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), triangles=n, limit=p.limit, materials=[q for q in core.LOOK if q in S], **p.about_())); print(f"{k:22s} {n:6d} of {p.limit:6d} triangles  {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2] - lo[2]:.2f} m  {', '.join(S)}", flush=True)
    if 'keep' in o:
        import signs
        os.makedirs(o['keep'], exist_ok=True); shared = hashlib.sha256(b''.join(open(os.path.join(d, f), 'rb').read() for d, L in ((HERE, ('core.py', 'steel.py', 'posters.py', 'stones.py', 'shallow.py')), (os.path.join(HERE, '..', 'kit'), ('pictures.py',)), (os.path.join(HERE, '..', 'street-life'), ('draw.py', 'shapes.py'))) for f in L)).hexdigest()
        def kept(k, f):
            def get():
                p = os.path.join(o['keep'], f'{name}-{k}-{signs.short(f, shared)}.npz')
                if not os.path.exists(p): np.savez(p, *[np.zeros(0) if a is None else a.astype('f4') for a in f()])
                with np.load(p) as z: return tuple(None if z[q].size == 0 else z[q] for q in sorted(z.files, key=lambda n: int(n.split('_')[1])))
            return get
        for k, f in list(core.ART.items()): core.ART[k] = kept(k, f)
    else: core.ART = {k: (lambda f=f: tuple(None if a is None else a.astype('f4') for a in f())) for k, f in core.ART.items()}          # the same roundings as from the folder
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); b = core.write(out, made); print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    t = o.get('table', None if only else os.path.join(home, 'pieces.json'))
    if t:
        with open(t, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table) + '\n]\n')


# ---- floors
def halves(P, n, d):
    """A convex outline cut by the line n.p = d: the part below it and the part above it (None if there is none)."""
    P = np.asarray(P, float); h = P@n - d
    if (h < 1e-6).all(): return P, None
    if (h > -1e-6).all(): return None, P
    a, b = [], []
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if h[i] <= 1e-6: a.append(P[i])
        if h[i] >= -1e-6: b.append(P[i])
        if (h[i] < -1e-6 and h[j] > 1e-6) or (h[i] > 1e-6 and h[j] < -1e-6): q = P[i] + (P[j] - P[i])*h[i]/(h[i] - h[j]); a.append(q); b.append(q)
    return np.array(a), np.array(b)


def stripe(polys, a, b, w, mark):
    """Every open outline is cut along the stripe from a to b, w wide (as an endless line); what lies in it gets the mark. polys: [(outline, mark or None, slab)]."""
    a, b = np.asarray(a, float), np.asarray(b, float); u = (b - a)/np.linalg.norm(b - a); n = np.array([-u[1], u[0]]); m = n@a; out = []
    for P, k, s in polys:
        if k is not None: out.append((P, k, s)); continue
        low, rest = halves(P, n, m - w/2); mid, high = halves(rest, n, m + w/2) if rest is not None else (None, None)
        out += [(q, t, s) for q, t in ((low, None), (mid, mark), (high, None)) if q is not None]
    return out


def shape(polys, O, mark, tight=False):
    """The same for everything inside a convex outline (against the clock), such as a disc. tight: slabs the outline does not reach stay whole."""
    O = np.asarray(O, float); out = []; lo, hi = O.min(0) - 1e-6, O.max(0) + 1e-6
    for P, k, s in polys:
        if k is not None or (tight and ((np.max(P, 0) <= lo).any() or (np.min(P, 0) >= hi).any())): out.append((P, k, s)); continue
        for i in range(len(O)):
            e = O[(i + 1) % len(O)] - O[i]; n = np.array([e[1], -e[0]])/np.linalg.norm(e); P, away = halves(P, n, n@O[i])
            if away is not None: out.append((away, None, s))
            if P is None: break
        if P is not None: out.append((P, mark, s))
    return out


def grid(x0, x1, y0, y1, w, h, shift=.5):
    """Slabs of about w by h, every second row moved along by `shift` of a slab."""
    ys = np.linspace(y0, y1, max(1, round((y1 - y0)/h)) + 1); out = []; k = 0; n = max(1, round((x1 - x0)/w)); w = (x1 - x0)/n
    for j in range(len(ys) - 1):
        xs = np.r_[x0, x0 + w*(np.arange(1 - (j % 2 and shift > 0), n) + (shift if j % 2 else 0)), x1]
        for a, b in zip(xs[:-1], xs[1:]):
            if b - a > 1e-4: out.append((np.array([(a, ys[j]), (b, ys[j]), (b, ys[j + 1]), (a, ys[j + 1])]), None, k)); k += 1
    return out


def lay(p, polys, z, looks, tone, up=1):
    """looks: mark -> (material, linear colour or function without arguments); tone(slab) -> (material, linear colour) for the rest."""
    from shapes import TILE
    seen = {}
    for P, k, s in polys:
        area = abs(sum(P[i][0]*P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0]*P[i][1] for i in range(len(P))))/2
        if area < 2e-7: continue
        keep = [i for i in range(len(P)) if np.linalg.norm(P[i] - P[i - 1]) > 2e-4]; P = P[keep]
        if len(P) < 3: continue
        if k is None and s not in seen: seen[s] = (*tone(s), p.r.random(2), int(p.r.integers(2)))
        m, c, o, turned = seen[s] if k is None else (*looks[k], (0., 0.), 0)
        c = c() if callable(c) else c; T = TILE[m]; F = [(0, i, i + 1) for i in range(1, len(P) - 1)]; F = [f for f in F if abs(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])) > 1e-7]
        if F: p.add(m, [(*q, z) for q in P], [(0, 0, up)]*len(P), [((q[1], q[0]) if turned else (q[0], q[1]))/np.array(T) + o for q in P], F if up > 0 else [f[::-1] for f in F], c)


# ---- walls and stairs
def wall(p, mat, a, b, z0, z1, tint='ffffff', uvk=1., look=None):
    """An upright wall over the line a -> b; its front lies to the right of that direction (from (0, 0) to (1, 0) it looks to -y), or towards the point `look`. z0, z1: numbers or pairs."""
    from shapes import TILE
    a, b = np.asarray(a, float), np.asarray(b, float); u = b - a; L = np.linalg.norm(u); u = u/L; n = np.array([u[1], -u[0], 0.]); T = TILE[mat]/uvk; z0, z1 = [np.broadcast_to(z, 2) for z in (z0, z1)]
    if look is not None and n[:2]@(np.asarray(look, float)[:2] - a) < 0: n = -n
    s0 = a@u if abs(u[0]) > .7 else a@u; P = [(*a, z0[0]), (*b, z0[1]), (*b, z1[1]), (*a, z1[0])]; F = [f for f in ((0, 1, 2), (0, 2, 3)) if np.linalg.norm(np.cross(np.subtract(P[f[1]], P[f[0]]), np.subtract(P[f[2]], P[f[0]]))) > 1e-7]
    p.oriented(mat, P, [n]*4, [(s0/T, z0[0]/T), ((s0 + L)/T, z0[1]/T), ((s0 + L)/T, z1[1]/T), (s0/T, z1[0]/T)], F, tint)


def bow(p, mat, prof, X, tint='ffffff', uvk=1., toward=None, smooth=True, uv0=0.):
    """A line of (y, z) drawn along X; it looks to the left of the line when one goes along it looking to +x is `toward` (dy, dz) at its middle."""
    from shapes import TILE
    Q = np.asarray(prof, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; T = TILE[mat]/uvk; t = np.gradient(Q, L, axis=0) if len(Q) > 2 and smooth else None; X = np.asarray(X, float); m = Q[len(Q)//2]
    for i in range(len(Q) - 1):
        e = (Q[i + 1] - Q[i])/(L[i + 1] - L[i]); n = np.array([-e[1], e[0]]); n = n*(np.sign(n@np.asarray(toward, float)) or 1); N = [n, n] if t is None else [(lambda v: v*np.sign(v@n)/np.linalg.norm(v))(np.array([-q[1], q[0]])) for q in (t[i], t[i + 1])]
        for a, b in zip(X[:-1], X[1:]): p.oriented(mat, [(a, *Q[i]), (b, *Q[i]), (b, *Q[i + 1]), (a, *Q[i + 1])], [(0, *N[0]), (0, *N[0]), (0, *N[1]), (0, *N[1])], [(a/T, (uv0 + L[i])/T), (b/T, (uv0 + L[i])/T), (b/T, (uv0 + L[i + 1])/T), (a/T, (uv0 + L[i + 1])/T)], [(0, 1, 2), (0, 2, 3)], tint)


def flat(p, mat, P, look, tint='ffffff', uvk=1., axes=None):
    """One flat convex face with metres of the picture; look: its normal."""
    from shapes import TILE
    P = np.asarray(P, float); T = TILE[mat]/uvk; n = np.asarray(look, float); k = int(np.argmax(np.abs(n))); u, v = axes or {0: (1, 2), 1: (0, 2), 2: (0, 1)}[k]
    p.oriented(mat, P, [n/np.linalg.norm(n)]*len(P), [(q[u]/T, q[v]/T) for q in P], [f for f in ((0, i, i + 1) for i in range(1, len(P) - 1)) if np.linalg.norm(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])) > 1e-7], tint)


def stairs(p, x0, n, rise, tread, y0, y1, z0=0., tint='4a4643', edge='b9b7b2', mat='Granite', nose=.03):
    """n risers up along +x from (x0, z0), each with a pale strip in its tread. Gives back x and z of the top edge. Lengths of tread: n - 1."""
    r = p.r; Y = np.linspace(y0, y1, max(2, round((y1 - y0)/1.3) + 1)); from core import lin
    for i in range(n):
        x, z = x0 + i*tread, z0 + (i + 1)*rise
        for a, b in zip(Y[:-1], Y[1:]):
            c = lin(tint)*r.uniform(.86, 1.12); flat(p, mat, [(x, a, z - rise), (x, b, z - rise), (x, b, z), (x, a, z)], (-1, 0, 0), c*.85)
            if i < n - 1: flat(p, mat, [(x, a, z), (x + .035, a, z), (x + .035, b, z), (x, b, z)], (0, 0, 1), c); flat(p, 'Paint', [(x + .035, a, z), (x + .075, a, z), (x + .075, b, z), (x + .035, b, z)], (0, 0, 1), edge); flat(p, mat, [(x + .075, a, z), (x + tread, a, z), (x + tread, b, z), (x + .075, b, z)], (0, 0, 1), c)
    m = (y0 + y1)/2; p.ramp((x0 - tread*.5, m, z0), (x0 + (n - .5)*tread, m, z0 + n*rise), y1 - y0)
    for i in range(n): p.hits_box((x0 + i*tread, y0, z0 - .3), (x0 + (i + 1)*tread, y1, z0 + (i + 1)*rise)) if i < n - 1 else None
    return x0 + (n - 1)*tread, z0 + n*rise


def rail(p, P, r=.021, tint='c4c7c9', posts=(), foot=0., second=None):
    """A handrail of steel tube through the points P, with posts down to foot(x, y) or a number, and a second tube `second` lower."""
    p.rod('Metal', P, r, 10, tint)
    if second: p.rod('Metal', [(q[0], q[1], q[2] - second) for q in P], r*.7, 8, tint)
    for q in posts: z = foot(q[0], q[1]) if callable(foot) else foot; p.rod('Metal', [(q[0], q[1], z), q], r*.9, 8, tint)


def picture(p, u, x0, x1, z0, z1, y):
    """One picture of the printed sheet, u its corners there, upright at y and looking to -y."""
    p.poly('Print', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])])
