"""What every metro station needs: the ten materials with their pictures, bent sheets, lamps and boxes, and the writer of the .glb.

A Part is a Piece of street-life/shapes.py (box, prism, lathe, rod ...) that also knows lights, ramps and boxes to bump into.
Colours are sRGB hex; they go into the corners and multiply the picture, so one white metal gives gold, bronze and steel."""
import os, sys, json, struct, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('kit', 'street-life'):
    if os.path.join(HERE, '..', d) not in sys.path: sys.path.append(os.path.join(HERE, '..', d))
import numpy as np
from math import cos, sin, tau, pi, sqrt
import pictures, shapes
from pictures import band, normal, orm
from shapes import lin, turn, circle, rounded

# material -> (picture, roughness, metal, light it gives (linear) or None, metres of one picture)
LOOK = {'Marble': ('marble', 1, 1, None, 2.4), 'Granite': ('granite', 1, 1, None, 1.2), 'Paint': ('paint', 1, 1, None, 1.), 'Metal': ('metal', 1, 1, None, 1.), 'Concrete': ('concrete', 1, 1, None, 2.),
        'Lamp': (None, .3, 0, (1., .95, .86), 1.), 'Glass': (None, .06, 0, None, 1.), 'MosaicA': ('mosaic_a', 1, 1, None, 1.), 'MosaicB': ('mosaic_b', 1, 1, None, 1.), 'Print': ('print', .45, 0, None, 1.)}
for m, q in LOOK.items(): shapes.TILE[m] = q[4]
SEE_THROUGH = {'Glass': .16}
N = 1024
S = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)**2*(3 - 2*np.clip((a - lo)/(hi - lo), 0, 1))
rgb = lambda h: np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)])


# ---- pictures
def marble():
    """Polished cream limestone in sheets, 2.4 m: courses of 30 cm, sheets of 40 to 80 cm, hair joints, soft clouds and a few rusty veins."""
    n = 2048; r = np.random.default_rng(5); cloud, mid, fine = band(n, 1, 9, 1, 1, 2.2), band(n, 8, 50, 2, 1, 2), band(n, 90, 500, 3); vein = S(band(n, 2, 11, 4, 1, 2.6) + .35*band(n, 12, 90, 8, 1, 2), 1.1, 2.4)
    y = np.arange(n)/n*8; j = y.astype(int); joint = np.ones((n, n)); tone = np.ones((n, n)); hue = np.zeros((n, n)); px = np.arange(n)/n*2.4
    for k in range(8):
        cut = np.cumsum(r.choice([.4, .6, .6, .8], 9)); cut = np.r_[0, cut[cut < 2.1], 2.4]; cut = (cut + r.uniform(0, .6)); row = j == k; d = np.full(n, 9.); t = np.zeros(n); h = np.zeros(n)
        for a, b in zip(cut[:-1], cut[1:]):
            q = (px - a) % 2.4; on = q < b - a; t[on] = r.normal(1, .022); h[on] = r.normal(0, 1); d = np.minimum(d, np.minimum(q, 2.4 - q))
        joint[row] = S(d, .0006, .0018); tone[row] = t; hue[row] = h
    e = np.minimum(y - j, 1 - y + j)*.3; joint = joint*S(e, .0006, .0018)[:, None]
    g = tone*(.915 + .020*cloud + .012*mid + .006*fine - .035*vein); warm = np.clip(.5 + .16*hue + .22*cloud*.5 + .45*vein, 0, 1)[..., None]
    c = g[..., None]*(rgb('f5eee4')*(1 - warm) + rgb('f2e4cf')*warm)*(.78 + .22*joint[..., None]); return c, orm(.7 + .3*joint, np.clip(.24 + .03*cloud + .3*(1 - joint), .1, 1), 0.), normal(.5*joint + .012*mid, .8)


def granite():
    """Polished granite, 1.2 m, nearly white: grains in three greys; the floor's corner colours make it grey, black or red-brown."""
    a, b, c, cloud = band(N, 90, 330, 11), band(N, 60, 240, 12), band(N, 160, 480, 13), band(N, 1, 7, 14, 1, 2); flow = band(N, 2, 12, 15, 1, 2.)
    g = .70 + .10*np.clip(a, -1.6, 2.4) + .07*np.clip(b, -1.5, 2) + .05*c + .035*cloud + .022*flow; pale = S(b, 1.5, 2.3); g = np.clip(g*(1 - pale*.1) + .22*pale, .15, 1); worn = band(N, 1, 6, 16)
    return np.stack([g, g*.985, g*.965], 2), orm(np.ones((N, N)), np.clip(.20 + .05*worn + .03*a, .08, 1), 0.), None


def paint():
    """Paint, plaster and plastic, 1 m, white: faint clouds and finger marks."""
    cloud, fine = band(N, 1, 8, 21), band(N, 60, 300, 22); g = .975 + .004*cloud + .003*fine; return np.stack([g, g, g*.995], 2), orm(np.ones((N, N)), np.clip(.38 + .015*cloud, 0, 1), 0.), None


def metal():
    """Bright metal, 1 m, nearly white: soft smears and brushing."""
    cloud, brush = band(N, 1, 10, 31), band(N, 30, 420, 32, .06, 1); g = .93 + .015*cloud + .012*brush; return np.stack([g, g, g], 2), orm(np.ones((N, N)), np.clip(.30 + .02*cloud + .02*brush, .1, 1), 1.), None


def concrete():
    """Dusty tunnel concrete, 2 m: brake dust, pores, runs of water."""
    cloud, mid, fine, run = band(N, 1, 8, 41), band(N, 8, 60, 42), band(N, 90, 420, 43), band(N, 5, 80, 44, 1, .06); pit = S(band(N, 50, 200, 45), 2.0, 2.8)
    g = .70 + .05*cloud + .035*mid + .03*fine - .05*np.clip(run, 0, 3) - .2*pit; return np.stack([g, g*.975, g*.94], 2), orm(1 - .4*pit, np.clip(.86 + .04*cloud, 0, 1), 0.), normal(.3*mid + .2*fine - 1.5*pit, .9)


ART = {'marble': marble, 'granite': granite, 'paint': paint, 'metal': metal, 'concrete': concrete}      # mosaics and prints join from their own files


# ---- parts
class Part(shapes.Piece):
    def __init__(s, name, what, seed=1, limit=60000):
        super().__init__(name, what, seed=seed, limit=limit); s.hits, s.ramps, s.lights, s.ends, s.more = [], [], [], None, {}

    def spot(s, q): return (s.M[-1]@np.array([*q, 1.]))[:3]

    def hits_box(s, lo, hi):
        a, b = s.spot(lo), s.spot(hi); lo, hi = np.minimum(a, b), np.maximum(a, b); s.hits.append(dict(middle=((lo + hi)/2).tolist(), size=(hi - lo).tolist()))

    def light(s, at, size, lumen, warm=4000, **k): s.lights.append(dict(at=s.spot(at).tolist(), size=list(size), warm=warm, lumen=lumen, **k))

    def ramp(s, a, b, width): s.ramps.append({'from': s.spot(a).tolist(), 'to': s.spot(b).tolist(), 'width': width})

    def sheet(s, mat, f, A, B, toward, tint='ffffff', uv=None, tints=None, flat=False):
        """A bent face f(a, b) -> points over a grid A, B (both rows x columns). toward: a point it looks at, or a direction (dx, dy, dz, 0). uv: function or None for metres."""
        A, B = np.broadcast_arrays(np.asarray(A, float), np.asarray(B, float)); P = f(A, B); R, C = A.shape; T = shapes.TILE[mat]; e = 1e-4; du, dv = f(A + e, B) - f(A - e, B), f(A, B + e) - f(A, B - e); n = np.cross(du, dv); L = np.linalg.norm(n, axis=2)
        t = np.asarray(toward, float); look = np.broadcast_to(t[:3], P.shape) if len(t) == 4 else t - P; sign = np.sign((n*look).sum(2)); sign = np.where(sign == 0, 1, sign); n = n*sign[..., None]/np.maximum(L, 1e-15)[..., None]
        i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); q = (i*C + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + C + 1], 1), np.stack([q, q + C + 1, q + C], 1)]); V = P.reshape(-1, 3); W = n.reshape(-1, 3)
        k = np.round(V[F], 5); F = F[~((k[:, 0] == k[:, 1]).all(1) | (k[:, 1] == k[:, 2]).all(1) | (k[:, 0] == k[:, 2]).all(1))]; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); bad = (g*W[F].sum(1)).sum(1) < 0; F = np.where(bad[:, None], F[:, ::-1], F); keep = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 2e-10; F = F[keep]
        U = (np.stack([A, B], 2)/T if uv is None else uv(A, B)).reshape(-1, 2); s.add(mat, V, W, U, F, tint if tints is None else np.asarray(tints).reshape(-1, 3))

    def tiles(s, mat, X, Y, z, colour, up=1, uvscale=1.):
        """A flat floor cut along the lines X and Y; colour(i, j) gives sRGB hex, a linear colour, (material, colour) or None for a hole."""
        for i in range(len(X) - 1):
            for j in range(len(Y) - 1):
                c = colour(i, j)
                if c is None: continue
                m, c = c if isinstance(c, tuple) else (mat, c); T = shapes.TILE[m]*uvscale; P = [(X[i], Y[j], z), (X[i + 1], Y[j], z), (X[i + 1], Y[j + 1], z), (X[i], Y[j + 1], z)]; k = ((X[i]*7.3 + Y[j]*3.1) % 1., (X[i]*2.7 + Y[j]*9.7) % 1.)
                if m == 'Granite' and (i*7 + j*3) % 2: uv = [(q[1]/T + k[0], q[0]/T + k[1]) for q in P]
                else: uv = [(q[0]/T + k[0], q[1]/T + k[1]) for q in P]
                s.add(m, P, [(0, 0, up)]*4, uv, [(0, 1, 2), (0, 2, 3)] if up > 0 else [(0, 2, 1), (0, 3, 2)], c)

    def bar(s, mat, a, b, w, d, n, tint='ffffff', caps=False):
        """A straight bar from a to b, w wide, d deep behind its front face; n looks out of the front."""
        a, b, n = (np.asarray(q, float) for q in (a, b, n)); u = b - a; u = u/np.linalg.norm(u); v = np.cross(n, u); v = v/np.linalg.norm(v); n = np.cross(u, v); c = [v*w/2, -v*w/2, -v*w/2 - n*d, v*w/2 - n*d]
        for i in range(4): j = (i + 1) % 4; s.poly(mat, [a + c[i], a + c[j], b + c[j], b + c[i]], None, tint)
        if caps: s.poly(mat, [a + q for q in c][::-1], None, tint); s.poly(mat, [b + q for q in c], None, tint)

    def writing(s, text, at, high, mat='Metal', tint='ffffff', deep=.006, middle=True, wide=None, face=None):
        """Standing letters: at = foot, they look to -y (turn with p.at). face: put (x, z) -> point on a bent wall."""
        import draw; V, F = draw.word(text); V = V*high/draw.cap(); L = V[:, 0].max(); k = min(1, (wide or 1e9)/L); V = V*[k, 1]; V[:, 0] -= L*k/2 if middle else 0
        E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); a = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = np.where(a[:, None] < 0, F[:, ::-1], F); F = F[np.abs(a) > 4e-8]; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); have = {tuple(e) for e in E.tolist()}; rim = [e for e in E.tolist() if (e[1], e[0]) not in have]
        put = face or (lambda x, z, o: np.stack([x + at[0], np.full_like(x, at[1]) - o, z + at[2]], 1)); A = put(V[:, 0], V[:, 1], deep); B = put(V[:, 0], V[:, 1], 0.); n = np.cross(A[F[:, 1]] - A[F[:, 0]], A[F[:, 2]] - A[F[:, 0]]); n = n.sum(0)/np.linalg.norm(n.sum(0)); s.add(mat, A, np.tile(n, (len(A), 1)), V, F, tint)
        for i, j in rim: s.poly(mat, [A[j], A[i], B[i], B[j]], None, tint)

    def done(s):
        """As in shapes.py, without what became a line when its corners were rounded."""
        S = super().done()
        for q in S.values(): t = q['V'][q['F']].astype('<f4').astype(float); q['F'] = q['F'][np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9]
        return S

    def about_(s):
        """The entry for pieces.json, without what the arrays say."""
        R = lambda a: [round(float(x), 3) + 0. for x in a]; f = lambda d: {k: R(v) if isinstance(v, (list, tuple, np.ndarray)) else v for k, v in d.items()}
        return dict(**({'length': s.length} if s.length else {}), **s.more, hit=[f(h) for h in s.hits], ramps=[f(h) for h in s.ramps], lights=[f(h) for h in s.lights])


# ---- the file
def jpg(a, q=90):
    d = tempfile.mkdtemp(); pictures.save(d, 'p', a, q); p = os.path.join(d, 'p.jpg'); b = open(p, 'rb').read(); os.remove(p); os.rmdir(d); return b


def write(path, pieces):
    """pieces: [(name, {material: arrays})]."""
    blob, views, acc, images, textures, mats, seen, art = bytearray(), [], [], [], [], [], {}, {}
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    def picture(name, i):
        if (name, i) not in seen: images.append(dict(name=f"Metro_{name}_{('color', 'orm', 'normal', 'light')[i]}", mimeType='image/jpeg', bufferView=view(jpg(art[name][i])))); textures.append(dict(source=len(images) - 1, sampler=0)); seen[name, i] = len(textures) - 1
        return dict(index=seen[name, i])
    used = [m for m in LOOK if any(m in S for _, S in pieces)]
    for m in used:
        tex, rough, metal, light, _ = LOOK[m]; q = dict(roughnessFactor=rough, metallicFactor=metal); g = dict(name=m, pbrMetallicRoughness=q); mats.append(g)
        if tex:
            if tex not in art: art[tex] = ART[tex]()
            q['baseColorTexture'] = picture(tex, 0)
            if art[tex][1] is not None: q['metallicRoughnessTexture'] = picture(tex, 1)
            if art[tex][2] is not None: g['normalTexture'] = picture(tex, 2)
        if tex and len(art[tex]) > 3: g['emissiveTexture'] = picture(tex, 3); g['emissiveFactor'] = [1., 1., 1.]
        if m in SEE_THROUGH: g['alphaMode'] = 'BLEND'; q['baseColorFactor'] = [.10, .13, .13, SEE_THROUGH[m]]
        if light: g['emissiveFactor'] = list(light)
    nodes, meshes = [], []
    for name, S in pieces:
        prims = []
        for m in used:
            if m not in S: continue
            s = S[m]; V, W, F = s['V'], s['N'], s['F']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); Q = np.stack([W[:, 0], W[:, 2], -W[:, 1]], 1).astype('<f4'); UV = s['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]; big = len(P) > 65535
            col = np.concatenate([np.round(np.clip(s['C'], 0, 1)*255), np.full((len(P), 1), 255)], 1).astype('u1')
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126), COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(F.astype('<u4' if big else '<u2').ravel(), 'SCALAR', 5125 if big else 5123), material=used.index(m)))
        nodes.append(dict(name=name, mesh=len(meshes))); meshes.append(dict(name=name, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings metro'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(path)
