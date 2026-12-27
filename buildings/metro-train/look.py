"""Paints of the train, their pictures, the shade under the car, and all pieces in one .glb."""
import os, io, json, struct, tempfile, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from math import cos, sin, sqrt
import pictures
from pictures import band

# material -> (picture, roughness, metal, own colour (linear), light it gives: None, a strength for an even lamp, or 'picture')
LOOK = {'Paint': ('paint', .13, 0, None), 'Plastic': ('plastic', .30, 0, None), 'Steel': ('steel', .34, 1, None), 'Dark': ('dark', .75, 0, None), 'Floor': ('floor', .42, 0, None), 'Seat': ('seat', .46, 0, None),
        'Signs': ('signs', .38, 0, None), 'Screen': ('screen', .12, 0, 'picture'), 'Lamp': (None, .4, 0, 'even'), 'Glass': (None, .04, 0, None)}
TILES = {'Paint': 2.4, 'Plastic': 1.6, 'Steel': .4, 'Dark': 1.3, 'Floor': .8, 'Seat': .25, 'Signs': 1., 'Screen': 1., 'Lamp': 1., 'Glass': 1.}
OPEN = ('Glass',)


def paint():
    """Lacquer: even, a breath of brake dust that the wash leaves behind."""
    n = 512; c = band(n, 1, 7, 3); f = band(n, 50, 200, 4); a = np.clip(1 - .018*np.clip(c, 0, 3) - .004*f, 0, 1); return np.stack([a, a**1.05, a**1.12], 2), pictures.orm(np.ones((n, n)), np.clip(.85 + .11*c*.5 + .05*band(n, 4, 40, 5), .5, 1)), None


def plastic():
    n = 512; c = band(n, 1, 6, 13); a = np.clip(1 - .012*np.clip(c, 0, 3) - .003*band(n, 60, 220, 14), 0, 1); return np.stack([a, a, a**1.05], 2), pictures.orm(np.ones((n, n)), np.clip(.85 + .08*c*.5 + .04*band(n, 8, 60, 15), .5, 1)), None


def steel():
    """Brushed tube and sheet: fine lines along, a few finger marks."""
    n = 512; l = band(n, 40, 240, 23, .04, 1.); m = band(n, 2, 12, 24); a = np.clip(.95 + .025*l - .02*np.clip(m, 0, 3), 0, 1); return np.stack([a, a*.995, a*.98], 2), pictures.orm(np.ones((n, n)), np.clip(.8 + .07*l + .10*np.clip(m, 0, 2), .4, 1), 1.), None


def dark():
    """What hangs under the car: old paint under brown brake dust."""
    n = 512; c = band(n, 1, 9, 33); f = band(n, 20, 160, 34); d = np.clip(.42 + .22*c + .10*f, 0, 1)[..., None]; a = (1 - .10*f[..., None]*.5)*(np.array([1., 1., 1.])*(1 - d*.45) + np.array([.62, .50, .38])*d*.45); return np.clip(a, 0, 1), pictures.orm(np.ones((n, n)), np.clip(.75 + .2*d[..., 0], .4, 1)), None


def floor():
    """Blue floor sheet, full of light and dark grains of one to three millimetres."""
    n = 1024; r = np.random.default_rng(41); a = np.ones((n, n, 3)); y, x = np.mgrid[-6:7, -6:7]
    for k in range(8000):
        i, j = r.integers(n, size=2); s = r.uniform(1.5, 3.0); t = r.uniform(0, 3.14); u, v = x*cos(t) + y*sin(t), -x*sin(t) + y*cos(t); m = np.clip(1.3 - np.hypot(u/s, v/s/r.uniform(.5, 1)), 0, 1)[..., None]; c = np.array([(2.6, 2.5, 2.2), (1.8, 1.75, 1.55), (.50, .55, .70), (1.35, 1.3, 1.2)][int(r.choice(4, p=[.5, .25, .15, .10]))]); q = np.ix_((i + y[:, 0]) % n, (j + x[0]) % n); a[q] = a[q]*(1 - m) + c*m
    a = a*(1 - .012*band(n, 1, 8, 42))[..., None]; h = band(n, 90, 330, 43)*.5; return np.clip(a*.40, 0, 1), pictures.orm(np.ones((n, n)), np.clip(.84 + .025*band(n, 1, 10, 44) + .03*h, .4, 1)), pictures.normal(h, .035)


def seat():
    """Smooth plastic with a fine grain, rubbed shiny here and there."""
    n = 512; h = band(n, 40, 120, 53); a = np.clip(.97 + .012*h - .01*band(n, 1, 6, 54), 0, 1); return np.stack([a, a, a], 2), pictures.orm(np.ones((n, n)), np.clip(.85 + .08*band(n, 1, 7, 55), .4, 1)), pictures.normal(h, .08)


def signs_(): import signs; return signs.sheet(), None, None
def screen_(): import signs; return signs.screens(), None, None


ART = dict(paint=paint, plastic=plastic, steel=steel, dark=dark, floor=floor, seat=seat, signs=signs_, screen=screen_)


def shade(S, only=('Dark', 'Steel'), top=1.2, n=24, reach=.9):
    """How much light each corner under the car sees, times its colour. Above `top` nothing is painted dark: flat walls stay flat, the game makes its own corners there."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V, F, b = [], [], 0
    for s in S.values(): V.append(s['V']); F.append(s['F'] + b); b += len(s['V'])
    tree = None; r = []
    for i in range(n): z = sqrt((i + .5)/n); a = i*2.39996; q = sqrt(1 - z*z); r.append((q*cos(a), q*sin(a), z))
    r = np.array(r)
    for name, s in S.items():
        s['ao'] = np.ones(len(s['V'])); I = np.flatnonzero(s['V'][:, 2] < top) if name in only else []
        if not len(I): continue
        if tree is None: tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())
        N, W, C = s['N'], s['V'], s['F']; mid = W[C].mean(1); go = np.zeros_like(W); c = np.zeros(len(W))
        for i in range(3): np.add.at(go, C[:, i], mid - W[C[:, i]]); np.add.at(c, C[:, i], 1)
        go = go/np.maximum(c, 1)[:, None]; L = np.linalg.norm(go, axis=1); start = W + go/np.maximum(L, 1e-9)[:, None]*np.minimum(L*.25, .02)[:, None] + N*.0015; known = {}
        for i in I.tolist():
            key = tuple(np.round(np.r_[W[i]*200, N[i]*4]).astype(int))
            if key not in known:
                m = N[i]; t = np.cross(m, (0, 0, 1.) if abs(m[2]) < .9 else (1., 0, 0)); t = t/np.linalg.norm(t); u = np.cross(m, t); o = Vector(start[i]); hit = 0.
                for d in (r[:, :1]*t + r[:, 1:2]*u + r[:, 2:]*m).tolist():
                    h = tree.ray_cast(o, d, reach)
                    if h[0] is not None: hit += 1 - .6*h[3]/reach
                known[key] = max(.18, 1 - .9*hit/n)
            s['ao'][i] = known[key]
    return S


def file_of(a, kind='JPEG', q=90):
    d = tempfile.mkdtemp()
    pictures.save(d, 'p', a, q); p = os.path.join(d, 'p.jpg'); b = open(p, 'rb').read(); os.remove(p); os.rmdir(d); return b


def write(path, pieces):
    """pieces: [(name, {paint: arrays})]."""
    blob, views, acc, images, textures, mats, seen, art = bytearray(), [], [], [], [], [], {}, {}
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    def picture(name, i):
        if (name, i) not in seen: images.append(dict(name=f"Metro_{name}_{('color', 'orm', 'normal')[i]}", mimeType='image/jpeg', bufferView=view(file_of(art[name][i])))); textures.append(dict(source=len(images) - 1, sampler=0)); seen[name, i] = len(textures) - 1
        return dict(index=seen[name, i])
    used = [m for m in LOOK if any(m in S for _, S in pieces)]
    for m in used:
        tex, rough, metal, light = LOOK[m]; q = dict(roughnessFactor=rough, metallicFactor=metal, baseColorFactor=[1, 1, 1, 1]); M = dict(name=m, pbrMetallicRoughness=q); mats.append(M)
        if m == 'Glass': q['baseColorFactor'] = [.055, .062, .070, .30]; M['alphaMode'] = 'BLEND'; M['doubleSided'] = True
        if light == 'even': M['emissiveFactor'] = [1, 1, 1]
        if tex:
            if tex not in art: art[tex] = ART[tex]()
            q['baseColorTexture'] = picture(tex, 0)
            if art[tex][1] is not None: q['metallicRoughnessTexture'] = picture(tex, 1)
            if art[tex][2] is not None: M['normalTexture'] = picture(tex, 2)
            if light == 'picture': M['emissiveTexture'] = q['baseColorTexture']; M['emissiveFactor'] = [1, 1, 1]
    nodes, meshes = [], []
    for name, S in pieces:
        prims = []
        for m in used:
            if m not in S: continue
            s = S[m]; V, N, F = s['V'], s['N'], s['F']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV = s['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]; big = len(P) > 65535
            col = np.concatenate([np.round(np.clip(s['C']*s['ao'][:, None], 0, 1)*65535), np.full((len(P), 1), 65535)], 1).astype('<u2')
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126), COLOR_0=accessor(col, 'VEC4', 5123, normalized=True)), indices=accessor(F.astype('<u4' if big else '<u2').ravel(), 'SCALAR', 5125 if big else 5123), material=used.index(m)))
        nodes.append(dict(name=name, mesh=len(meshes))); meshes.append(dict(name=name, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings metro train'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    if not images: [doc.pop(k) for k in ('images', 'textures', 'samplers')]
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(path)
