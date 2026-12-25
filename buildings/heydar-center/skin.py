"""The white skin: two smooth sheets (skin.json: the control points, solved from twelve photographs, see README.md), cut into panels along
their flow lines, with folds where one shell slides under the next, rounded edges, and the undersides back to the glass.
u runs from the north-west foot over the roof to the plaza (E) or to the lip of the big arch (W); w runs along the building, from the arches to the tall end."""
import os, json
import numpy as np
import mason

NET = {k: np.array(v) for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skin.json'))).items()}
UW, WW, UE, WE = 32, 20, 66, 42                  # cells of the two sheets; they share the seam W: w = 20, E: w = 0, u up to 32
WHITE = np.array([.835, .805, .755]); DARK = .16
rng = np.random.default_rng(2012)


def basis(t, d=False):
    if d: return np.stack([-(1 - t)**2/2, (3*t*t - 4*t)/2, (-3*t*t + 2*t + 1)/2, t*t/2], -1)
    return np.stack([(1 - t)**3/6, (3*t**3 - 6*t*t + 4)/6, (-3*t**3 + 3*t*t + 3*t + 1)/6, t**3/6], -1)


def net(p, u, v, frame=True):
    """Point on the smooth sheet, its two directions and its outward normal."""
    C = NET[p]; nu, nv = C.shape[0] - 3, C.shape[1] - 3; u, v = np.broadcast_arrays(np.clip(u, 0, nu), np.clip(v, 0, nv)); i, j = np.minimum(u.astype(int), nu - 1), np.minimum(v.astype(int), nv - 1)
    a, b, da, db = basis(u - i), basis(v - j), basis(u - i, True), basis(v - j, True); P, A, B = (np.zeros(u.shape + (3,)) for _ in range(3))
    for x in range(4):
        for y in range(4):
            c = C[i + x, j + y]; P += (a[..., x]*b[..., y])[..., None]*c
            if frame: A += (da[..., x]*b[..., y])[..., None]*c; B += (a[..., x]*db[..., y])[..., None]*c
    if not frame: return P
    return P, A, B, unit(np.cross(A, B))


def unit(a): return a/np.maximum(np.linalg.norm(a, axis=-1), 1e-9)[..., None]
def ease(t): t = np.clip(t, 0, 1); return t*t*(3 - 2*t)


# --- the folds, traced in the photographs: at which v of the net each one runs. home: its line w; side: +1 if the shell with the larger w lies on top
FOLDS = [
    dict(name='F1', home=12, side=1, line=[(53, 12.8), (54.6, 14.1), (55.6, 14.8), (56.9, 15), (57.6, 14.6), (58.9, 13.2), (60.2, 11.6), (61.4, 10.7), (62.6, 10.3), (64.4, 10.5), (66, 11.)], up=1.0, under=1.6, span=(52.5, 58.5)),
    dict(name='F2', home=19, side=1, line=[(55.5, 20), (56.6, 20.4), (57.8, 20.8), (59, 21), (60.1, 20.9), (60.6, 20.4), (61.5, 19.4), (62.4, 18.4), (63.4, 17.8), (64.9, 17.8), (66, 18.3)], up=1.0, under=2.3, span=(54.5, 60.5)),
    dict(name='F3', home=26, side=1, line=[(58.5, 25.2), (60.1, 25.3), (61.4, 25.4), (62.5, 25.6), (63.2, 26.2), (64, 26.7), (65.2, 27), (66, 27.2)], up=.9, under=2.6, span=(56.5, 62.)),
    dict(name='F4', home=37, side=-1, line=[(52, 37.8), (54.1, 37.2), (55.9, 36.7), (57.4, 36.3), (58.5, 36), (59.5, 36.2), (60.4, 36.6), (61.5, 37.3), (62.5, 37.8), (63.9, 38.2), (66, 37.8)], up=.6, under=1.5, span=(51.5, 57.)),
    dict(name='G3', home=20, side=-1, line=[(0, 21), (3.6, 19.5), (7.8, 19), (11.5, 20), (14.5, 20.2), (17.1, 20.4), (20, 20.8)], up=.9, under=1.5, span=(19.2, 9.)),
    dict(name='G2', home=28, side=-1, line=[(0, 28.4), (3.8, 27), (7.6, 26.8), (12.1, 28), (15.1, 29.3), (18.8, 29.4), (22, 29.4)], up=1.3, under=1.6, span=(20.4, 11.5)),
    dict(name='G1', home=35, side=-1, line=[(0, 34), (3.9, 33.4), (8.2, 33.8), (14.4, 35.4), (18.1, 36.6), (22, 37)], up=1.6, under=1.7, span=(21.6, 13.))]


def amount(f, u):
    """How far the fold is open at u: 0 where it dies out in the skin, 1 at its foot."""
    a, b = f['span']; t = np.clip((np.asarray(u, float) - a)/(b - a), 0, 1); return t*t*(3 - 2*t)


def drift(u, w):
    """The lines of the skin bend as the folds do."""
    u, w = np.broadcast_arrays(np.asarray(u, float), np.asarray(w, float)); south, north = ease((u - 40)/12), ease((36 - u)/14)
    out = np.zeros(u.shape)
    for part, share in (('F', south), ('G', north)):
        fs = sorted([f for f in FOLDS if f['name'][0] == part], key=lambda f: f['home']); X = [0.] + [f['home'] for f in fs] + [float(WE)]; D = [np.zeros(u.shape)] + [smoothline(f['line'], u) - f['home'] for f in fs] + [np.zeros(u.shape)]
        for k in range(len(X) - 1):
            m = (w >= X[k]) & ((w < X[k + 1]) | (k == len(X) - 2)); t = (w - X[k])/(X[k + 1] - X[k])
            # a cubic through the four neighbours, so that no rib gets a corner at a fold
            sl = lambda i: (D[i + 1] - D[i - 1])/(X[i + 1] - X[i - 1]) if 0 < i < len(X) - 1 else ((D[1] - D[0])/(X[1] - X[0]) if i == 0 else (D[-1] - D[-2])/(X[-1] - X[-2]))
            h = X[k + 1] - X[k]; val = (2*t**3 - 3*t*t + 1)*D[k] + (t**3 - 2*t*t + t)*h*sl(k) + (3*t*t - 2*t**3)*D[k + 1] + (t**3 - t*t)*h*sl(k + 1); out += np.where(m, val*share, 0)
    return out


def smoothline(line, u):
    q = np.array(line, float); g = np.arange(-6., UE + 6.01, .25); y = np.interp(g, q[:, 0], q[:, 1]); k = np.exp(-.5*(np.arange(-12, 13)*.25/.75)**2); y = np.convolve(np.pad(y, 12, 'edge'), k/k.sum(), 'valid'); return np.interp(u, g, y)


LINES = sorted({f['home'] for f in FOLDS}); SHELLS = list(zip([0] + LINES, LINES + [WE]))
REACH = 6.5                                      # cells over which a shell swells up to its rim


def round_tip(u, w):
    """The corner of the sheet at the end of the tongue is drawn in to a round tip."""
    s, t = np.clip((UE - u)/3.2, 0, None), np.clip(w/1.6, 0, None); a, b = np.clip(1 - s, 0, 1)**2, np.clip(1 - t, 0, 1)**2; return u - 3.2*.25*a*b, w + 1.6*.25*a*b


def point(p, u, w, shell=None):
    """Point of the finished skin. shell: (low w, high w) of the piece it belongs to; two shells meet a fold line at different heights."""
    if p == 'W':                                 # over the glass ground floor the skin rolls under
        P, A, B, n = net('W', u, w); t = np.clip((np.asarray(u, float) - 30.4)/1.6, 0, 1); return P - n*(.75*t**2.2*ease(np.asarray(w, float)/2.)*ease((WW - np.asarray(w, float))/3.))[..., None]
    u, w = np.broadcast_arrays(np.asarray(u, float), np.asarray(w, float)); u, w = round_tip(u, w) if shell[0] == 0 else (u, w)
    P, A, B, n = net('E', u, np.clip(w + drift(u, w), 0, WE)); d = np.zeros(np.shape(w))
    for f in FOLDS:
        a = amount(f, u); on_high = shell[0] >= f['home']; far = np.abs(w - f['home']); room = 6. if far.size else 1
        fall = np.clip(1 - far/REACH, 0, 1); top = on_high == (f['side'] > 0)
        d = d + np.where(top, f['up']*fall**1.5, -f['under']*fall**2)*a
    d = d*(1 - .98*ease((u - 62.6)/2.8))                                     # at their feet the folds melt into the paving
    P = P + n*d[..., None]
    # the foot sweeps out into the paving
    flat = unit(n*[1, 1, 0]); steep = np.clip(1.15 - n[..., 2], 0, 1); foot = np.clip(1 - np.maximum(P[..., 2], 0)/2.8, 0, 1)**2.2*steep*(ease((u - 56)/6) + .8*ease((14 - u)/6)*ease((w - 14)/5)*(1 - .75*ease((w - 39)/3))); P = P + flat*(1.5*foot)[..., None]
    P[..., 2] += .34*ease((16.5 - w)/4)*ease((u - 49)/14)*np.clip(1 - P[..., 2]/6, 0, 1)                    # the tongue ends in a rounded lip over the paving
    P[..., 2] *= 1 - .66*ease((u - 63.2)/2.8)*ease((5 - w)/5)                 # and its tip runs out flat
    return P


def skin_at(p, u, w, shell=None):
    e = .02; a, b = point(p, u + e, w, shell) - point(p, u - e, w, shell), point(p, u, w + e, shell) - point(p, u, w - e, shell); return point(p, u, w, shell), unit(np.cross(a, b)), a/(2*e), b/(2*e)


# --- panels
def lines(marks, inner):
    """Lines of the mesh across a row of panels: (value, side: -1, 0 or 1 beside the joint, share inside the panel, number of the panel)."""
    out = []
    for k in range(len(marks) - 1):
        a, b = marks[k], marks[k + 1]; out += [(a, 0, k), (a, 1, k)] + [(a + (b - a)*(i + 1)/(inner + 1), 0, k) for i in range(inner)] + [(b, -1, k)]
    out.append((marks[-1], 0, len(marks) - 2)); out = np.array(out); joint = np.isin(out[:, 0], marks) & (out[:, 1] == 0); return out, joint


def spacing(M, i): return np.linalg.norm(M, axis=-1)


GRIDS = {}
def sheet(p, us, ws, shell, inner_u, inner_w, heavy):
    """One piece of skin, panel by panel, with a groove at every joint."""
    L = [lines(us[a:b + 1], n) for a, b, n in inner_u]; U = np.concatenate([x[0][(0 if i == 0 else 1):] + [0, 0, inner_u[i][0]] for i, x in enumerate(L)]); ju = np.concatenate([x[1][(0 if i == 0 else 1):] for i, x in enumerate(L)]); W, jw = lines(ws, inner_w)
    u, w = np.meshgrid(U[:, 0], W[:, 0], indexing='ij'); _, _, A, B = skin_at(p, u, w, shell); la, lb = np.linalg.norm(A, axis=2), np.linalg.norm(B, axis=2)
    du = np.gradient(np.asarray(us)); dw = np.gradient(np.asarray(ws)); size_u = la*np.interp(U[:, 0], us, du)[:, None]; size_w = lb*np.interp(W[:, 0], ws, dw)[None, :]
    rib, cross = heavy(u, w); rib = rib*np.clip((size_w - .30)/.35, 0, 1); cross = cross*np.clip((size_u - .35)/.4, 0, 1)*np.clip((size_w - .30)/.35, 0, 1)
    wide_u, wide_w = np.maximum(cross, .010), np.maximum(rib, .012)           # half widths in metres
    u = u + U[:, 1][:, None]*np.minimum(wide_u/np.maximum(la, .05), .22*np.interp(U[:, 0], us, du)[:, None]); w = w + W[:, 1][None, :]*np.minimum(wide_w/np.maximum(lb, .05), .22*np.interp(W[:, 0], ws, dw)[None, :])
    P, N, _, _ = skin_at(p, u, w, shell); edge_u, edge_w = np.zeros(len(U), bool), np.zeros(len(W), bool); edge_u[[0, -1]] = True; edge_w[[0, -1]] = True
    gu, gw = (ju & ~edge_u)[:, None]*(cross > .002), (jw & ~edge_w)[None, :]*(rib > .002); deep = np.maximum(gu*cross*1.3, gw*rib*1.5); P = P - N*deep[..., None]
    tone = 1 + rng.normal(0, .016, (len(us), len(ws))); C = tone[U[:, 2].astype(int)][:, W[:, 2].astype(int)]
    C = np.where(gu, 1 - .62*np.clip(cross/.018, 0, 1), C); C = np.where(gw, 1 - (1 - DARK)*np.clip(rib/.03, 0, 1), C)
    UV = np.stack([w*2.4, u*2.8], -1)/3.; GRIDS[p, shell] = dict(P=P, N=N, u=u, w=w, U=U, W=W); lay('HeroSkin', P, N, UV, WHITE*C[..., None])


def lay(mat, P, N, UV, C):
    """A net of quads. Everything here is in x, y to the back, z up."""
    nu, nw = P.shape[:2]; F = mason.grid_faces(nw, nu); mason.put(mat, P.reshape(-1, 3)*[1, -1, 1], N.reshape(-1, 3)*[1, -1, 1], F, UV.reshape(-1, 2), np.broadcast_to(C, P.shape).reshape(-1, 3))


def marks_w(a, b, step):
    m = np.linspace(a, b, max(1, round((b - a)/step)) + 1); return m


def skins():
    us = np.arange(0, UW + 1.); full = np.concatenate([us, np.arange(UW + .5, UE + .1, .5)])
    front = lambda u, w: (np.full(u.shape, .031), np.full(u.shape, .018))
    def wing(u, w):
        s = ease((u - 36)/8); body = .5 + .5*np.sin(np.pi*np.clip((u - 44)/(66 - 44), 0, 1))                # the ribs of the wing are heavy in the middle and thin out at both ends
        half = np.abs(w - np.round(w)) > .2; bare = ease((u - 17)/3)*ease((37 - u)/4)                    # over the tall end the panels are twice as wide
        return (.031 + s*(.004 + .016*body))*np.where(half, 1 - bare, 1), .016 + .006*s
    sheet('W', us, np.linspace(0, WW, 61), None, [(0, UW, 4)], 1, front)
    for a, b in SHELLS: sheet('E', full, marks_w(a, b, .5), (a, b), [(0, UW, 4), (UW, len(full) - 1, 1)], 3, wing)


def fold_edges():
    """The step at each fold: rounded rim, underside, dark glass strip, and the shell below that runs on under it."""
    for f in FOLDS:
        k = LINES.index(f['home']); low, high = GRIDS['E', SHELLS[k]], GRIDS['E', SHELLS[k + 1]]; top, bot = (high, low) if f['side'] > 0 else (low, high); it, ib = (0, -1) if f['side'] > 0 else (-1, 0)
        a = amount(f, top['U'][:, 0]); r = np.nonzero(a > 1e-4)[0]; r = np.arange(max(r[0] - 1, 0), min(r[-1] + 2, len(a))); a = a[r][:, None]
        T, n, B = top['P'][r, it], top['N'][r, it], bot['P'][r, ib]; inner = top['P'][r, it + (6 if it == 0 else -6)]; t = inner - T; t = unit(t - (t*n).sum(1)[:, None]*n)
        gap = np.maximum(((T - B)*n).sum(1), 0)[:, None]; a = np.minimum(a, gap/1.1); thick = np.minimum((1.5 if f['name'][0] == 'G' else .8)*a, gap*(.62 if f['name'][0] == 'G' else .42)); deep = 1.6*a; q = np.minimum(.16*a, thick*.4)
        chain = [T] + [T - n*q + n*q*np.cos(x) - t*q*np.sin(x) for x in (.5, 1.05, np.pi/2)] + [T - n*thick - t*q, T - n*thick*1.02, T - n*thick + t*deep, B + t*deep*1.02, B]
        norm = [n] + [n*np.cos(x) - t*np.sin(x) for x in (.5, 1.05, np.pi/2)] + [-t, -n, -n, None, None]; v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))])
        def strip(i, j, na, nb, mat='HeroSkin', c=WHITE, uv=None): lay(mat, np.stack([chain[i], chain[j]], 1), np.stack([na, nb], 1), np.stack([np.stack([v/3, np.full(len(v), i*.1)], 1), np.stack([v/3, np.full(len(v), i*.1 + .1)], 1)], 1), c)
        for i in range(3): strip(i, i + 1, norm[i], norm[i + 1])
        strip(3, 4, -t, -t); strip(4, 5, -n, -n); strip(5, 6, -n, -n); strip(6, 7, -t, -t, 'HeroGlass', np.array([.8, .8, .8])); strip(7, 8, bot['N'][r, ib], bot['N'][r, ib])
        f['chain'] = chain; f['rows'] = r; f['t'], f['n'], f['v'], f['a'] = t, n, v, a
