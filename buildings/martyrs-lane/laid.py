"""Stone, metal and flowers for the memorials: pictures, shade, weather and the .glb with one mesh for each piece.
The bodies come from street-life/shapes.py (class Piece): x to the right, y to the back, z up, the front looks to -y."""
import io, os, sys, json, struct, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path += [p for p in (os.path.join(HERE, '..', 'street-life'),) if p not in sys.path]
import shapes, pictures, glb
from shapes import Piece, turn, lin

# material -> (picture, roughness, metal, colour (linear), light of its own (linear) or None). The colour of a corner multiplies the picture.
LOOK = {'Limestone': ('slabs', 1., 0., None, None), 'Marble': ('marble', 1., 0., None, None), 'Granite': ('granite', 1., 0., None, None), 'Polished': ('polished', 1., 0., None, None),
        'Bronze': ('bronze', 1., 1., None, None), 'BronzeOld': ('patina', 1., 1., None, None), 'MarbleGrey': ('greymarble', 1., 0., None, None), 'Gilt': (None, .32, 1., None, None), 'Steel': (None, .38, 1., None, None), 'Iron': (None, .45, 0., None, None), 'Petals': (None, .7, 0., None, None),
        'Leaf': (None, .75, 0., None, None), 'Crystal': (None, .04, 0., None, None), 'LampGlass': (None, .12, 0., None, None), 'Flame': (None, .9, 0., (0., 0., 0.), (1., .36, .05))}
shapes.TILE.update(Limestone=3.6, Marble=2., Granite=1., Polished=1., Bronze=.8, BronzeOld=.8, MarbleGrey=2.4)
STONE = ('Limestone', 'Marble', 'Granite', 'Polished')
B = pictures.band; S01 = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)


def slabs(n=2048):
    """Sawn aglay as it hangs on the tower, 3.6 m: courses of 45 to 80 cm, slabs 70 to 130 cm long, thin joints filled nearly level; one slab in six is honey yellow. Nearly white: the corners give the paint."""
    r = np.random.default_rng(5); H = np.cumsum([0, .45, .80, .45, .55, .80, .55]); y = np.arange(n)/n*3.6; j = np.searchsorted(H, y, 'right') - 1; fy = np.minimum(y - H[j], H[j + 1] - y); X = np.arange(n)/n*3.6; tone, hue, edge, slide = (np.zeros((n, n)) for _ in range(4)); fine, mid = B(n, 120, 700, 51), B(n, 10, 60, 52)
    for k in range(6):
        w = r.uniform(.7, 1.3, 4); c = np.r_[0, np.cumsum(w)/w.sum()*3.6]; x = (X + r.uniform(0, 3.6)) % 3.6; i = np.searchsorted(c, x, 'right') - 1; q = j == k; tone[q] = r.normal(0, .030, 4)[i]; hue[q] = np.where(r.random(4) < .20, 2.8, r.uniform(-.9, .8, 4))[i]; edge[q] = np.minimum(x - c[i], c[i + 1] - x); slide[q] = r.uniform(.2, 1., 4)[i]
    e = np.minimum(edge, fy[:, None]) + .0005*mid; joint = 1 - S01(e, .0010, .0030); vein = B(n, 2, 14, 53, .22, 1)*slide; pit = S01(B(n, 60, 220, 54), 2.4, 3.1); v = .87*(1 + tone + .012*fine + .010*mid + .020*vein - .10*pit)
    c = v[..., None]*(1 + (hue + .7*vein)[..., None]*np.array([.012, -.006, -.040])); c = c*(1 - .26*joint[..., None]); return c, pictures.orm(1 - .3*joint, np.clip(.80 + .03*fine, 0, 1)), pictures.normal(-.4*joint - .35*pit + .05*fine, 1.)


def marble(n=1024):
    """White marble, 2 m: soft grey clouds, a few thin veins."""
    v = np.abs(B(n, 1, 7, 61)); w = np.abs(B(n, 2, 14, 62)); f = B(n, 60, 400, 63); t = .92*(1 - .028*np.exp(-(v/.07)**2) - .018*np.exp(-(w/.05)**2) + .012*B(n, 1, 6, 64) + .008*f)
    return t[..., None]*np.array([1., .995, .975]), pictures.orm(np.ones((n, n)), np.clip(.34 + .04*f, 0, 1)), pictures.normal(.05*f, .6)


def greymarble(n=1024):
    """Grey marble with darker clouds and pale cracks, for steps."""
    a, b, c, f = B(n, 1, 6, 71), B(n, 3, 24, 72), B(n, 12, 80, 73), B(n, 60, 400, 74); w = B(n, 2, 20, 75); t = np.clip(.78 + .045*a + .055*b + .045*c + .03*f + .10*np.exp(-(w/.045)**2), .25, 1)
    return t[..., None]*np.array([1., .99, .98]), pictures.orm(np.ones((n, n)), np.clip(.50 + .05*f + .05*b, 0, 1)), pictures.normal(.10*f + .05*c, .6)


def grains(n, seed, k):
    a, b = B(n, 70, 170, seed), B(n, 60, 150, seed + 1); return .86*(1 + k*np.tanh(a*1.4) + .6*k*np.tanh(b*1.7) - 2*k*(b < -1.6))


def granite(n=1024):
    """Flamed granite, 1 m; paint and corner colour decide grey, red or black."""
    g = grains(n, 71, .13); return g[..., None]*np.ones(3), pictures.orm(np.ones((n, n)), np.clip(.62 + .05*B(n, 60, 200, 73), 0, 1)), pictures.normal(.35*B(n, 60, 260, 74), .9)


def polished(n=1024):
    """The same stone, polished like a mirror, with dust and fingers on it."""
    g = grains(n, 75, .16); d = B(n, 1, 12, 77); return g[..., None]*np.ones(3), pictures.orm(np.ones((n, n)), np.clip(.09 + .025*d + .01*B(n, 20, 200, 78), .04, .3)), pictures.normal(.02*d, .3)


def bronze(n=512):
    a, b, c = B(n, 1, 7, 81), B(n, 10, 60, 82), B(n, 40, 200, 83); t = np.clip(.86*(1 + .07*a + .025*b + .015*c), .3, 1); return t[..., None]*np.array([1, .98, .93]), pictures.orm(np.ones((n, n)), np.clip(.46 + .02*b + .05*a, .2, .8), np.clip(.55 - .06*a, 0, 1)), pictures.normal(.8*b + .2*c, .14)


def patina(n=512):
    """Bronze gone dull: hammered, nearly no shine."""
    a, b, c = B(n, 1, 7, 84), B(n, 6, 40, 85), B(n, 40, 200, 86); t = np.clip(.86*(1 + .10*a + .05*b + .03*c), .3, 1); return t[..., None]*np.array([1, .98, .93]), pictures.orm(np.ones((n, n)), np.clip(.62 + .04*b + .05*a, .4, .9), np.clip(.36 - .06*a, 0, 1)), pictures.normal(.6*b + .4*c, .34)


ART = dict(slabs=slabs, marble=marble, granite=granite, polished=polished, bronze=bronze, patina=patina, greymarble=greymarble)


def skin(p, mat, V, F, tint='ffffff', N=None, sharp=None):
    """Any closed skin into a Piece; pictures from the three sides, flat shading unless normals are given."""
    V, F = np.asarray(V, float), np.asarray(F, int); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); T = shapes.TILE.get(mat, 1.); ax = np.abs(g).argmax(1)
    v = V[F].reshape(-1, 3); a = np.repeat(ax, 3); n = np.repeat(g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None], 3, 0) if N is None else np.asarray(N)[F].reshape(-1, 3)
    p.add(mat, v, n, np.where(a[:, None] == 0, v[:, [1, 2]], np.where(a[:, None] == 1, v[:, [0, 2]], v[:, [0, 1]]))/T, np.arange(len(v)).reshape(-1, 3), tint)


def clay(p, skins, scale, at=(0, 0, 0), yaw=0., mat='Bronze', tint='7a6a58'):
    """Skins of kit/posed.py (y towards the viewer) into a Piece: turned to the game's axes, scaled, set on its spot. yaw: degrees against the clock seen from above."""
    with p.at(turn(z=yaw, at=at, size=scale)):
        for V, F, N in skins: skin_soft(p, mat, V*[1, -1, 1], F[:, ::-1], N*[1, -1, 1], tint)


def skin_soft(p, mat, V, F, N, tint):
    """A smooth skin: corners are shared inside each of the three directions its picture comes from."""
    ax = np.abs(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])).argmax(1); u, j = np.unique(F*3 + ax[:, None], return_inverse=True); i, a = u//3, u % 3; v = V[i]; p.add(mat, v, N[i], np.where(a[:, None] == 0, v[:, [1, 2]], np.where(a[:, None] == 1, v[:, [0, 2]], v[:, [0, 1]]))*1.7, j.reshape(-1, 3), tint)


def shade(S, length=None, quick=False):
    """Sky seen by each corner, dirt in hollows and runs of rain on stone. length: a running piece, its neighbours keep light out too and both ends come out the same."""
    names = list(S); k = 3*max(1.5, max(np.abs(s['V'][:, :2]).max() for s in S.values())); T = dict(S); T['~'] = dict(V=np.array([[-k, -k, 0], [k, -k, 0], [k, k, 0], [-k, k, 0.]]), N=np.array([[0, 0, 1.]]*4), F=np.array([[0, 1, 2], [0, 2, 3]]))
    if length:
        for m in names:
            for e in (-1, 1): T[f'~{m}{e}'] = dict(V=S[m]['V'] + [e*length, 0, 0], N=S[m]['N'], F=S[m]['F'])
    ao = {m: np.ones(len(s['V'])) for m, s in S.items()} if quick else glb.shade(T, reach=1.8, samples=48)
    for m, s in S.items():
        o, V, N = np.where(s['V'][:, 2] < -.02, .5, ao[m]), s['V'], s['N']
        if length and not quick:
            e = {}; key = lambda i: (*np.round(V[i, 1:], 3), *np.round(N[i], 1)); lo, hi = [np.nonzero(np.isclose(V[:, 0], x*length/2, atol=2e-4))[0] for x in (-1, 1)]
            for i in lo: e.setdefault(key(i), []).append(i)
            for j in hi:
                for i in e.get(key(j), ()): o[i] = o[j] = (o[i] + o[j])/2
        if m in STONE:
            q = V if not length else np.stack([np.zeros(len(V)), V[:, 1], V[:, 2]], 1); run = glb.noise3(q*[1, 1, .06], .16, 7)*.65 + glb.noise3(q*[1, 1, .1], .05, 8)*.35; w = .5 if m == 'Polished' else 1.
            t = (.38 + .62*np.clip(o*1.1, 0, 1))*(1 + w*.08*(glb.noise3(q, .8, 9) - .5))*(1 - w*.8*np.clip(run - .55, 0, 1)*(1 - np.abs(N[:, 2])))
        elif m in ('Bronze', 'BronzeOld'):          # rain leaves green streaks where the sky sees the metal, hollows stay black
            run = glb.noise3(V*[1, 1, .12], .14, 3)*.6 + glb.noise3(V*[1, 1, .18], .05, 4)*.4; green = np.clip((run - .5)*3 + (N[:, 2] - .3)*.7, 0, 1)*np.clip(o*1.3 - .2, 0, 1)*.55; t = (.16 + .84*np.clip(o*1.05, 0, 1)**1.3)[:, None]*(1 + green[:, None]*np.array([.0, .28, .26])); s['C'] = np.clip(s['C']*t, 0, 1); continue
        elif m in ('Flame', 'LampGlass'): t = np.ones(len(V))
        else: t = .30 + .70*o
        s['C'] = np.clip(s['C']*np.asarray(t)[:, None], 0, 1)
    return S


def jpg(a, q=90):
    d = tempfile.mkdtemp(); h = sys.stdout; sys.stdout = io.StringIO()
    try: pictures.save(d, 'p', a, q)
    finally: sys.stdout = h
    p = os.path.join(d, 'p.jpg'); b = open(p, 'rb').read(); os.remove(p); os.rmdir(d); return b


def clean(S):
    """Drops triangles that have no size once the corners are written with 32 bits; gives twisted flames the direction of their own faces."""
    for s in S.values():
        P = s['V'].astype('<f4').astype(float); F = s['F']; t = P[F]; s['F'] = F[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 2e-10]
    if 'Flame' in S:
        s = S['Flame']; V, F = s['V'], s['F']; _, w = np.unique(np.round(V, 6), axis=0, return_inverse=True); w = w.ravel(); t = V[F]; g = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); N = np.zeros((w.max() + 1, 3))
        for i in range(3): np.add.at(N, w[F[:, i]], g)
        s['N'] = (N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None])[w]
    for s in S.values():          # a sliver whose corners look the other way gets corners of its own
        V, F = s['V'], s['F']; t = V[F]; g = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); bad = np.nonzero((g*s['N'][F].sum(1)).sum(1) <= 0)[0]
        if len(bad):
            q = F[bad].ravel(); n = len(V); u = g[bad]/np.maximum(np.linalg.norm(g[bad], axis=1), 1e-15)[:, None]; F = F.copy(); F[bad] = n + np.arange(len(q)).reshape(-1, 3); s['F'] = F
            for k in s:
                if k not in ('F', 'N') and isinstance(s[k], np.ndarray) and len(s[k]) == n: s[k] = np.concatenate([s[k], s[k][q]])
            s['N'] = np.concatenate([s['N'], np.repeat(u, 3, 0)])


def write(path, pieces):
    """pieces: [(name, {material: arrays})]; one mesh each, at the origin, pictures shared."""
    blob, views, acc, images, textures, mats, seen = bytearray(), [], [], [], [], [], {}
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    used = [m for m in LOOK if any(m in S for _, S in pieces)]
    for m in used:
        tex, rough, metal, colour, light = LOOK[m]; g = dict(name=m, pbrMetallicRoughness=dict(roughnessFactor=rough, metallicFactor=metal)); q = g['pbrMetallicRoughness']
        if colour: q['baseColorFactor'] = [*colour, 1]
        if light: g['emissiveFactor'] = list(light)
        if tex:
            i = []
            for k, a in zip(('color', 'orm', 'normal'), ART[tex]()): images.append(dict(name=f'Memorial_{tex}_{k}', mimeType='image/jpeg', bufferView=view(jpg(a)))); textures.append(dict(source=len(images) - 1, sampler=0)); i.append(dict(index=len(textures) - 1))
            q['baseColorTexture'], q['metallicRoughnessTexture'], g['normalTexture'] = i
        mats.append(g)
    nodes, meshes = [], []
    for name, S in pieces:
        prims = []
        for m in used:
            if m not in S: continue
            s = S[m]; V, N, F = s['V'], s['N'], s['F']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); t = P[F]; F = F[~((t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1))]; N = N/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
            Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV = s['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]; col = np.concatenate([np.round(s['C']*255), np.full((len(P), 1), 255)], 1).astype('u1'); place = dict(TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126)) if LOOK[m][0] else {}
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), **place, COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(F.astype('<u4').ravel(), 'SCALAR', 5125), material=used.index(m)))
        nodes.append(dict(name=name, mesh=len(meshes))); meshes.append(dict(name=name, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings martyrs-lane'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(path)
