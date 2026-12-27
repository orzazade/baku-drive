"""From sculpted skins and cut stone to one .glb: colour of old bronze, shade, pictures, a mesh for every piece.
A part is (V, F, material, tone) in the game's axes (x right, y back, z up); `Piece.add` takes them, `bronze` paints."""
import io, os, json, struct, sys, tempfile
import numpy as np
import pictures, glb

# material -> (picture, roughness, metal). The numbers multiply the picture; colour of a corner multiplies it again.
LOOK = {'Bronze': ('bronze', 1., 1.), 'Granite': ('granite', 1., 0.), 'Marble': ('marble', 1., 0.), 'Limestone': ('limestone', 1., 0.), 'Water': (None, .06, 0.)}
TILE = {'Bronze': .8, 'Granite': .9, 'Marble': 1.6, 'Limestone': 1.6, 'Water': 1.}      # metres one picture covers


def art():
    """The four pictures: colour, (shade, roughness, metal), normal."""
    n = 512; B = pictures.band; g = lambda a, s: np.stack([a, s], -1); one = np.ones((n, n)); out = {}
    def nor(h, k): x, y = (np.roll(h, 1, 1) - np.roll(h, -1, 1))*k, (np.roll(h, 1, 0) - np.roll(h, -1, 0))*k; v = np.stack([x, y, one], -1); return v/np.linalg.norm(v, axis=2)[..., None]*.5 + .5
    lin = lambda c: np.where(c < .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4) - .055)
    a, b, c = B(n, 1, 7, 1), B(n, 10, 60, 2), B(n, 40, 200, 3); t = np.clip(1 + .035*a + .05*b + .05*c, .5, 1.6)[..., None]; warm = np.clip(.5 + .15*a, 0, 1)[..., None]
    out['bronze'] = lin(t*(np.array([.330, .300, .245])*warm + np.array([.275, .285, .255])*(1 - warm))), np.stack([one, np.clip((.56 + .05*b + .02*a), .3, .8), np.clip(.40 - .02*a, 0, 1)], -1), nor(.5*b + .5*c, .035)
    s, f, d = B(n, 60, 130, 4), B(n, 60, 150, 5), B(n, 2, 9, 6); t = np.clip(1 + .16*np.tanh(s*1.4) + .10*np.tanh(f*1.6) - .30*(f < -1.5) + .02*d, .3, 1.7)[..., None]; pink = np.clip(.5 + .35*s, 0, 1)[..., None]
    out['granite'] = lin(t*(np.array([.62, .56, .54])*pink + np.array([.54, .53, .54])*(1 - pink))), np.stack([one, np.clip(.44 + .05*s, .1, .9), 0*one], -1), nor(.4*s, .02)
    v = np.abs(B(n, 1, 6, 7)); v2 = B(n, 6, 40, 8); t = np.clip(1 - .12*np.exp(-(v/.10)**2) + .03*v2, .5, 1.2)[..., None]; out['marble'] = lin(t*np.array([.72, .70, .66])), np.stack([one, np.clip(.42 + .04*v2, .1, .9), 0*one], -1), nor(.3*v2, .02)
    p, q = B(n, 20, 120, 9), B(n, 2, 10, 10); t = np.clip(1 + .05*p + .05*q - .18*(p < -1.9), .4, 1.3)[..., None]; out['limestone'] = lin(t*np.array([.64, .56, .43])), np.stack([one, np.clip(.82 + .04*p, 0, 1), 0*one], -1), nor(p, .05)
    return out


class Piece:
    def __init__(s, name, what, limit=350000, hit='auto', raw=False): s.name, s.what, s.limit, s.hit, s.parts = name, what, limit, hit, []
    def add(s, V, F, mat, tone=(1, 1, 1), N=None, wet=1.): s.parts.append((np.asarray(V, float), np.asarray(F, np.int64), mat, np.broadcast_to(np.asarray(tone, float), (len(V), 3)).copy(), N, wet)); return s
    def clay(s, skins, scale, at=(0, 0, 0), yaw=0., mat='Bronze', tone=(1, 1, 1)):
        """Skins of posed.py: y towards the viewer. Turned to the game's axes, scaled, set on its spot. yaw: degrees clockwise from above. tone: a colour, or a function of the skin's corners."""
        a = np.radians(-yaw); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]])
        for V, F, N in skins: s.add((V*[1, -1, 1])@R.T*scale + np.asarray(at, float), F[:, ::-1], mat, tone(V) if callable(tone) else tone, (N*[1, -1, 1])@R.T)
        return s

    def grow(s, k):
        """The whole piece k times as big, when its real height is known; the foot stays as deep in the ground."""
        for q in s.parts: q[0][:] = q[0]*np.where(q[0][:, 2:] < 0, [k, k, 1.], k)
        return s

    def done(s, quick=False):
        """Material -> arrays, painted and shaded."""
        S = {}
        for m in LOOK:
            P = [p for p in s.parts if p[2] == m]
            if not P: continue
            V, N, F, C, UV, k = [], [], [], [], [], 0
            for v, f, _, c, nn, _ in P:
                if nn is None:
                    g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ok = np.linalg.norm(g, axis=1) > 1e-12; f, g = f[ok], g[ok]; g = g/np.linalg.norm(g, axis=1)[:, None]; vv = v[f].reshape(-1, 3); gg = np.repeat(g, 3, 0); cc = c[f].reshape(-1, 3); K = np.concatenate([np.round(vv, 5), np.round(gg, 3)], 1); _, i, j = np.unique(K, axis=0, return_index=True, return_inverse=True); v, nn, c, f = vv[i], gg[i], cc[i], j.reshape(-1, 3)
                w = np.abs(nn).argmax(1)      # flat pictures from three sides; the seam between them cuts the skin
                ax = np.abs(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])).argmax(1); K = f*3 + ax[:, None]; u, j = np.unique(K, return_inverse=True); i, a = u//3, u % 3; v, nn, c, f = v[i], nn[i], c[i], j.reshape(-1, 3)
                uv = np.where(a[:, None] == 0, v[:, [1, 2]], np.where(a[:, None] == 1, v[:, [0, 2]], v[:, [0, 1]]))/TILE[m]; V.append(v); N.append(nn); C.append(c); UV.append(uv); F.append(f + k); k += len(v)
            S[m] = dict(V=np.concatenate(V), N=np.concatenate(N), F=np.concatenate(F), C=np.concatenate(C), UV=np.concatenate(UV))
        ground = max(1.5, max(np.abs(x['V'][:, :2]).max() for x in S.values()))*3; lid = dict(V=np.array([[-ground, -ground, 0], [ground, -ground, 0], [ground, ground, 0], [-ground, ground, 0.]]), N=np.array([[0, 0, 1.]]*4), F=np.array([[0, 1, 2], [0, 2, 3]]))
        ao = {k: np.ones(len(x['V'])) for k, x in S.items()} if quick else glb.shade({**S, '~': lid}, reach=1.6, samples=32)
        for m, x in S.items():
            o = np.where(x['V'][:, 2] < -.02, .5, ao[m]); x['ao'] = o; paint = bronze if m == 'Bronze' else (lambda x, o: 1.) if m == 'Water' else stone; x['C'] = np.clip(x['C']*paint(x, o), 0, 1)
        return S


def mean_round(F, n, X, times=1):
    """Every corner's value mixed with its neighbours'."""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); c = np.maximum(np.bincount(E[:, 0], minlength=n), 1)
    for _ in range(times): X = np.stack([np.bincount(E[:, 0], X[E[:, 1], i], n)/c for i in range(X.shape[1])], 1)
    return X


def bronze(x, o):
    """Old bronze: dark brown, green where rain runs and stays, worn lighter on edges, black in the folds."""
    V, N, F = x['V'], x['N'], x['F']; key, j = np.unique(np.round(V, 4), axis=0, return_inverse=True); j = j.ravel(); W = np.zeros((len(key), 3)); W[j] = V; G = j[F]; M = np.zeros_like(W); M[j] = N; L = mean_round(G, len(W), W) - W; e = mean_round(G, len(W), np.linalg.norm(L, axis=1)[:, None]*0 + 1); cur = -(L*M).sum(1)
    E = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1); size = np.maximum(np.bincount(G[:, 0], E, len(W))/np.maximum(np.bincount(G[:, 0], minlength=len(W)), 1), 1e-4); cur = mean_round(G, len(W), np.clip(cur/size, -.5, .5)[:, None], 2)[j, 0]
    up = np.clip(N[:, 2]*.75 + .35, 0, 1); run = glb.noise3(V*[1, 1, .10], .10, 3)*.6 + glb.noise3(V*[1, 1, .16], .035, 4)*.4; patch = glb.noise3(V, .7, 5); open_ = np.clip(o*1.25 - .15, 0, 1); green = np.clip((run - .52)*3.2 + (up - .55)*.9 + (patch - .5)*.8, 0, 1)*open_*.75
    wear = np.clip(cur*7 - .15, 0, 1)*.8; dark = np.clip(.30 + .80*o, 0, 1)*(1 - .35*np.clip(-cur*5, 0, 1)); base = np.array([.36, .325, .30])*(1 + (glb.noise3(V, .35, 6) - .5)[:, None]*.25); c = base + (np.array([.36, .47, .46]) - base)*green[:, None]; c = c + (np.array([.72, .60, .46]) - c)*(wear*.55)[:, None]; return c*dark[:, None]


def stone(x, o):
    """A few percent from place to place, dirt in corners and dark runs down the sides."""
    V, N = x['V'], x['N']; side = 1 - np.abs(N[:, 2]); run = glb.noise3(V*[1, 1, .06], .16, 7)*.65 + glb.noise3(V*[1, 1, .1], .05, 8)*.35; t = (.40 + .60*np.clip(o*1.1, 0, 1))*(1 + .10*(glb.noise3(V, .8, 9) - .5))*(1 - np.clip(run - .55, 0, 1)*1.0*side); return t[:, None]*np.ones(3)


def jpg(a, q=90):
    d = tempfile.mkdtemp(); h = sys.stdout; sys.stdout = io.StringIO()
    try: pictures.save(d, 'p', a, q)
    finally: sys.stdout = h
    p = os.path.join(d, 'p.jpg'); b = open(p, 'rb').read(); os.remove(p); os.rmdir(d); return b


def write(path, pieces):
    """pieces: [(name, {material: arrays})]."""
    blob, views, acc, images, textures, mats = bytearray(), [], [], [], [], []
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    used = [m for m in LOOK if any(m in S for _, S in pieces)]; A = art()
    for m in used:
        tex, rough, metal = LOOK[m]; i = []
        if not tex: mats.append(dict(name=m, pbrMetallicRoughness=dict(roughnessFactor=rough, metallicFactor=metal))); continue
        for k, a in zip(('color', 'orm', 'normal'), A[tex]): images.append(dict(name=f'Statue_{tex}_{k}', mimeType='image/jpeg', bufferView=view(jpg(a)))); textures.append(dict(source=len(images) - 1, sampler=0)); i.append(dict(index=len(textures) - 1))
        mats.append(dict(name=m, pbrMetallicRoughness=dict(roughnessFactor=rough, metallicFactor=metal, baseColorTexture=i[0], metallicRoughnessTexture=i[1]), normalTexture=i[2]))
    nodes, meshes = [], []
    for name, S in pieces:
        prims = []
        for m in used:
            if m not in S: continue
            s = S[m]; V, N, F = s['V'], s['N'], s['F']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); t = P[F]; F = F[~((t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1))]; n = np.linalg.norm(N, axis=1)[:, None]; N = N/np.maximum(n, 1e-9); Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV = s['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]; col = np.concatenate([np.round(np.clip(s['C'], 0, 1)*255), np.full((len(P), 1), 255)], 1).astype('u1')
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126), COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(F.astype('<u4').ravel(), 'SCALAR', 5125), material=used.index(m)))
        nodes.append(dict(name=name, mesh=len(meshes))); meshes.append(dict(name=name, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings statues'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(path)
