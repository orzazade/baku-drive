"""Plain tools for the bridge pieces: bodies, how the pictures lie on them, soft and hard edges, and the file writer.

A piece is a list of flat faces. Each face knows its material, its corners in metres, the place of each corner in the picture and a colour
that is multiplied with the picture (paint, dirt at the foot, shade below ledges). x runs along the road, the front looks to -y, z is up.
"""
import json, struct
import numpy as np
import textures as T

SIZE = {'Concrete': (5., 5.), 'Facing': (5., 5.), 'Stone': (4., 4.), 'Iron': (2.5, 2.5)}
lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float)/12.92, ((np.asarray(c, float) + .055)/1.055)**2.4)


def paint(hexa, base):
    """The colour that turns a picture of mean colour `base` into paint of colour `hexa` (both as seen, #rrggbb)."""
    f = lambda h: lin([int(h[i:i + 2], 16)/255 for i in (1, 3, 5)]); return np.clip(f(hexa)/f(base), 0, 1)


WHITE = np.ones(3)


class Piece:
    def __init__(s, name, what, length=None, depth_note='', hit=(), stretch=None, limit=500, ends=False, ground=None):
        s.name, s.what, s.length, s.hit, s.stretch, s.limit, s.ends, s.ground = name, what, length, list(hit), stretch, limit, ends, ground
        s.faces = []; s.smooth = {}

    def face(s, mat, P, uv, tint=WHITE, group=None, soft=None):
        """P: corners against the clock seen from outside. group: faces of one group are shaded round, soft gives their normals outright."""
        P = np.asarray(P, float); uv = np.asarray(uv, float); n = np.cross(P[1] - P[0], P[2] - P[0]); n2 = np.cross(P[-2] - P[0], P[-1] - P[0]) if len(P) > 3 else n; n = n + n2
        if np.linalg.norm(n) < 1e-10: return
        t = np.broadcast_to(np.asarray(tint, float), (len(P), 3)) if np.ndim(tint) < 2 else np.asarray(tint, float); s.faces.append((mat, P, uv, t, n/np.linalg.norm(n), group))

    # ---- how a picture lies on a face
    def flat(s, mat, P, tint=WHITE, move=(0, 0), group=None, turn=False):
        """Picture laid on by the way the face looks, in metres of the world."""
        P = np.asarray(P, float); n = np.abs(np.cross(P[1] - P[0], P[2] - P[0]) + (np.cross(P[-2] - P[0], P[-1] - P[0]) if len(P) > 3 else 0)); w, h = SIZE[mat]
        sl = np.hypot(n[1], n[0])
        if n[2] > sl: a, b = P[:, 0], P[:, 1]
        elif n[1] >= n[0]: a, b = P[:, 0], P[:, 2]*np.hypot(1, n[2]/max(n[1], 1e-9))
        else: a, b = P[:, 1], P[:, 2]*np.hypot(1, n[2]/max(n[0], 1e-9))
        if turn: a, b = b, a
        s.face(mat, P, np.stack([a/w + move[0], b/h + move[1]], 1), tint, group)

    def band(s, mat, P, box, wide, a, b, tint=WHITE, group=None):
        """Picture taken from a band or field `box` = (left, low, right, high); a, b = place of each corner in it, 0..1 from low to high, a in metres of `wide`."""
        x0, y0, x1, y1 = box; s.face(mat, P, np.stack([x0 + np.asarray(a, float)/wide*(x1 - x0), y0 + np.asarray(b, float)*(y1 - y0)], 1), tint, group)

    # ---- bodies
    def box(s, mat, x0, x1, y0, y1, z0, z1, tint=WHITE, skip='', move=(0, 0), low=None, turn=False):
        """skip: letters of the sides nobody sees, l r (x), f b (y), d u (z). low: tint of the lower corners. Skipped sides must lie on another body."""
        c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); hi = np.asarray(tint, float); lo = hi if low is None else np.asarray(low, float)
        for k, q in dict(l=((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), r=((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), f=((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), b=((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)),
                         d=((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)), u=((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))).items():
            if k in skip: continue
            s.flat(mat, [c(*v) for v in q], np.array([hi if v[2] else lo for v in q]), move, turn=turn)

    def run(s, L, profile, looks, closed=True, xs=None, pick=None):
        """A profile drawn along the road: points (y, z) against the clock as seen from +x, looks[i] = how the face from point i to i+1 is painted:
        (material, band box or None, height in the band low, high, tint low, tint high). xs: places where it is cut across.
        pick(i, j): for cut j of face i the part (left, right) of the band's width, or None."""
        n = len(profile); X = [-L/2, L/2] if xs is None else list(xs)
        for i, j_ in ((i, j) for i in range(n if closed else n - 1) for j in range(len(X) - 1)):
            lo, hi = X[j_], X[j_ + 1]; at = np.array([lo, lo, hi, hi]) - X[0]
            k = looks[i]
            if k is None: continue
            (y0, z0), (y1, z1) = profile[i], profile[(i + 1) % n]; P = [(lo, y0, z0), (lo, y1, z1), (hi, y1, z1), (hi, y0, z0)]; mat, box, a, b, t0, t1 = k; tint = np.array([t0, t1, t1, t0])
            if box is None:
                w, h = SIZE[mat]; d = np.hypot(y1 - y0, z1 - z0); v = np.array([a, a + d, a + d, a])/h; s.face(mat, P, np.stack([at/L*max(1, round(L/w)), v], 1), tint)
            elif pick and pick(i, j_): u0, u1 = pick(i, j_); s.band(mat, P, box, 1., [u0, u0, u1, u1], [a, b, b, a], tint)
            else: s.band(mat, P, box, L, at, [a, b, b, a], tint)

    def loft(s, mat, rings, tints=None, caps=(True, True), closed=True, group='r', wide=None, v0=0., soft=True, box=None, high=None):
        """Skin over rings of points (each against the clock seen from above, first ring lowest). The picture goes round a whole number of times."""
        R = [np.asarray(r, float) for r in rings]; n = len(R[0]); w, h = SIZE[mat]; e = np.linalg.norm(np.roll(R[0], -1, 0) - R[0], axis=1); arc_ = np.r_[0, np.cumsum(e)]; k = max(1, round(arc_[-1]/w*4))/4/arc_[-1]
        v = v0
        for i in range(len(R) - 1):
            d = np.linalg.norm(R[i + 1] - R[i], axis=1).mean(); t0, t1 = (tints[i], tints[i + 1]) if tints is not None else (WHITE, WHITE)
            for j in range(n if closed else n - 1):
                q = (j + 1) % n; P = [R[i][j], R[i][q], R[i + 1][q], R[i + 1][j]]; u = [arc_[j]*k, arc_[j + 1]*k, arc_[j + 1]*k, arc_[j]*k]
                if box: x0, y0, x1, y1 = box; uv = [(x0 + (a*w % 1e9)/w*(x1 - x0), y0 + b*(y1 - y0)) for a, b in zip(u, (i/(len(R) - 1),)*2 + ((i + 1)/(len(R) - 1),)*2)]
                else: uv = [(u[0], v/h), (u[1], v/h), (u[2], (v + d)/h), (u[3], (v + d)/h)]
                s.face(mat, P, uv, np.array([t0, t0, t1, t1]), group if soft else None)
            v += d
        for on, r, t in ((caps[0], R[0][::-1], tints[0] if tints is not None else WHITE), (caps[1], R[-1], tints[-1] if tints is not None else WHITE)):
            if on: s.flat(mat, r, t)

    def tube(s, mat, a, b, r, n=6, tint=WHITE, caps=True, box=None, r1=None, group='t', turn=0.):
        """A round bar from a to b. With `box` the picture is a field of the Iron sheet."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d = d/L; e = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); e /= np.linalg.norm(e); f = np.cross(d, e); r1 = r if r1 is None else r1
        g = np.arange(n)/n*2*np.pi + turn; A = [a + r*(e*np.cos(t) + f*np.sin(t)) for t in g]; B = [b + r1*(e*np.cos(t) + f*np.sin(t)) for t in g]; box = box or T.IRON['plain']; x0, y0, x1, y1 = box; cu, cv = (x0 + x1)/2, (y0 + y1)/2; k = min(x1 - x0, y1 - y0)*.9; tie = (group, len(s.faces)) if group else None
        for i in range(n):
            j = (i + 1) % n; u = lambda q: x0 + (x1 - x0)*q/n; s.face(mat, [A[i], A[j], B[j], B[i]][::1], [(u(i), y0), (u(i + 1), y0), (u(i + 1), y1), (u(i), y1)], tint, tie)
        if caps:
            for P in (A[::-1], B): s.face(mat, P, [(cu + k*.5*np.cos(t), cv + k*.5*np.sin(t)) for t in g], tint)

    def plate(s, x0, x1, y, z0, z1, box, thick=.03, tint=WHITE, wide=None, part=(0, 1), ends=(True, True)):
        """A cut-out railing field: a closed thin slab with the drawing on both faces. Its narrow sides show the solid edge of the drawing."""
        a, b, c, d = box; u0, u1 = a + (c - a)*part[0], a + (c - a)*part[1]; y0, y1 = y - thick/2, y + thick/2; P = lambda x, yy, z: (x, yy, z); e = .004
        s.face('Iron', [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], [(u0, b), (u1, b), (u1, d), (u0, d)], tint); s.face('Iron', [P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], [(u1, b), (u0, b), (u0, d), (u1, d)], tint)
        for q, v in ((((x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1)), d - e), (((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)), b + e)): uu = [u0 + (u1 - u0)*(p[0] - x0)/(x1 - x0) for p in q]; s.face('Iron', q, [(w, v) for w in uu], tint)
        for x, u, f, on in ((x0, u0, 1, ends[0]), (x1, u1, -1, ends[1])):
            if not on: continue
            q = [P(x, y1, z0), P(x, y0, z0), P(x, y0, z1), P(x, y1, z1)][::f]; s.face('Iron', q, [(u, b + (d - b)*(p[2] - z0)/(z1 - z0)) for p in q], tint)

    def iron(s, x0, x1, y0, y1, z0, z1, tint=WHITE, box=None, skip=''):
        """A plain painted bar with square section, from a field of the Iron sheet, never stretched over its rim."""
        a, b, c, d = box or T.IRON['plain']; g = .006; a, b, c, d = a + g, b + g, c - g, d - g; k = len(s.faces); s.box('Iron', x0, x1, y0, y1, z0, z1, tint, skip)
        for i in range(k, len(s.faces)):
            m, P, uv, t, n, gr = s.faces[i]; w = np.ptp(uv, 0); f = max(w[0]/(c - a), w[1]/(d - b), 1); uv = uv - uv.min(0); off = ((k*.37) % 1*(c - a - w[0]/f), (k*.61) % 1*(d - b - w[1]/f)); s.faces[i] = (m, P, uv/f + (a, b) + np.array(off), t, n, gr)

    # ---- from faces to corners
    def mesh(s):
        """material -> points, normals, places, colours, triangles."""
        out = {}
        for mat in dict.fromkeys(f[0] for f in s.faces):
            F = [f for f in s.faces if f[0] == mat]; near = {}
            for f in F:
                if f[5] is not None:
                    A = .5*np.linalg.norm(np.cross(f[1][1] - f[1][0], f[1][2] - f[1][0]))
                    for p in f[1]: near.setdefault((f[5], *np.round(p, 4)), []).append((f[4], A))
            seen, V, tri = {}, [], []
            for _, P, uv, t, n, g in F:
                ids = []
                for p, q, c in zip(P, uv, t):
                    m = n
                    if g is not None:
                        m = sum(a*w for a, w in near[(g, *np.round(p, 4))] if a@n > .55); m = m/np.linalg.norm(m)
                    k = (*np.round(p, 5), *np.round(m, 3), *np.round(q, 5), *np.round(c, 3)); ids.append(seen.setdefault(k, len(seen)))
                    if ids[-1] == len(V): V.append((*p, *m, *q, *c))
                # four corners are cut along the shorter diagonal
                if len(ids) == 4: cut = ((0, 1, 2), (0, 2, 3)) if np.linalg.norm(P[0] - P[2]) <= np.linalg.norm(P[1] - P[3]) + 1e-6 else ((0, 1, 3), (1, 2, 3))
                else: cut = [(0, i, i + 1) for i in range(1, len(ids) - 1)]
                tri += [tuple(ids[i] for i in c) for c in cut]
            V = np.array(V); out[mat] = (V[:, :3], V[:, 3:6], V[:, 6:8], V[:, 8:11], np.array(tri))
        return out

    def turned(s, name, what, angle):
        """The same piece turned round z."""
        import copy
        q = copy.deepcopy(s); q.name, q.what = name, what; c, k = np.cos(angle), np.sin(angle); M = np.array([[c, -k, 0], [k, c, 0], [0, 0, 1]]); q.faces = [(m, P@M.T, uv, t, n@M.T, g) for m, P, uv, t, n, g in q.faces]; return q


# ------------------------------------------------------------------ the file

LOOK = {'Concrete': dict(tex='Concrete'), 'Facing': dict(tex='Facing'), 'Stone': dict(tex='Stone'), 'Iron': dict(tex='Iron', mask=True)}


def write(path, pieces, pictures):
    blob = bytearray(); views, accs, meshes, nodes, images, textures, mats = [], [], [], [], [], [], []

    def view(b, target=None):
        blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1

    def acc(a, kind, code, **k): accs.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=code, count=len(a), type=kind, **k)); return len(accs) - 1

    def pic(name):
        with open(pictures[name], 'rb') as f: images.append(dict(name='Bridge_' + name, mimeType='image/png' if pictures[name].endswith('png') else 'image/jpeg', bufferView=view(f.read())))
        textures.append(dict(source=len(images) - 1, sampler=0)); return dict(index=len(textures) - 1)
    order = []
    for k, d in LOOK.items():
        t = d['tex']; o = pic(t + '_orm'); m = dict(name='Bridge' + k, pbrMetallicRoughness=dict(baseColorTexture=pic(t + '_color'), metallicRoughnessTexture=o, metallicFactor=1, roughnessFactor=1), normalTexture=pic(t + '_normal'), occlusionTexture=o)
        if d.get('mask'): m.update(alphaMode='MASK', alphaCutoff=.5)
        mats.append(m); order.append(k)
    turn = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('<f4')
    for p in pieces:
        prims = []
        for mat, (V, n, uv, c, t) in p.mesh().items():
            Q = turn(V); col = np.concatenate([np.round(np.clip(c, 0, 1)*65535), np.full((len(c), 1), 65535)], 1).astype('<u2'); uv = np.stack([uv[:, 0], 1 - uv[:, 1]], 1).astype('<f4')
            prims.append(dict(attributes=dict(POSITION=acc(Q, 'VEC3', 5126, min=Q.min(0).tolist(), max=Q.max(0).tolist()), NORMAL=acc(turn(n), 'VEC3', 5126), TEXCOORD_0=acc(uv, 'VEC2', 5126), COLOR_0=acc(col, 'VEC4', 5123, normalized=True)),
                              indices=acc(t.astype('<u2').ravel(), 'SCALAR', 5123), material=order.index(mat)))
        meshes.append(dict(name=p.name, primitives=prims)); nodes.append(dict(name=p.name, mesh=len(meshes) - 1))
    blob.extend(bytes(-len(blob) % 4))
    doc = dict(asset=dict(version='2.0', generator='baku-buildings bridges'), scene=0, scenes=[dict(name='Bridges', nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=images, textures=textures,
               samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
