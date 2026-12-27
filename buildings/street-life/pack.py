"""Shade in the corners, and all pieces in one .glb: one mesh each at the origin, pictures shared."""
import io, os, json, struct, tempfile
import numpy as np
from math import cos, sin, tau, sqrt
import pictures

# material -> (picture, roughness, metal, own colour (linear) or None, light it gives (linear) or None)
LOOK = {'StreetMetal': ('metal', 1, 1, None, None), 'StreetSteel': ('steel', 1, 1, None, None), 'StreetStone': ('stone', 1, 1, None, None), 'StreetAshlar': ('ashlar', 1, 1, None, None), 'StreetWood': ('wood', 1, 1, None, None), 'StreetCloth': ('cloth', 1, 1, None, None),
        'StreetLeaf': ('leaf', 1, 1, None, None), 'StreetGoods': ('goods', 1, 1, None, None), 'StreetSigns': ('signs', 1, 1, None, None), 'StreetScreen': ('screens', .25, 0, None, (1., 1., 1.)), 'StreetGlass': (None, .06, 0, None, None),
        'LightRed': ('lens', .25, 0, (.30, .012, .010), (1., .030, .015)), 'LightAmber': ('lens', .25, 0, (.32, .12, .008), (1., .36, .012)), 'LightGreen': ('lens', .25, 0, (.010, .20, .11), (.02, 1., .46)),
        'LightStop': ('lens', .25, 0, (.30, .012, .010), (1., .030, .015)), 'LightGo': ('lens', .25, 0, (.010, .20, .11), (.02, 1., .46)), 'LightStrip': (None, .3, 0, (.55, .55, .55), (.02, 1., .46)), 'LightCount': ('count', .2, 0, (.8, .8, .8), (1., .10, .03))}
TILES = {'StreetMetal': 1., 'StreetSteel': 1., 'StreetStone': 1., 'StreetAshlar': 1.56, 'StreetWood': 1., 'StreetCloth': 1., 'StreetLeaf': .5, 'StreetGoods': 1.2, 'StreetSigns': 1.}


def shade(S, ground=True, reach=1.2, n=40, length=None):
    """How much sky each corner sees, times its colour. Rays from a spot a little inside each triangle's corner; corners that share a place and a side share the answer."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V = np.concatenate([s['V'] for s in S.values()]); k = np.cumsum([0] + [len(s['V']) for s in S.values()]); F = np.concatenate([s['F'] + k[i] for i, s in enumerate(S.values())])
    if length: b = len(V); V = np.concatenate([V, V - [length, 0, 0], V + [length, 0, 0]]); F = np.concatenate([F, F + b, F + 2*b])      # the neighbours keep light out too
    P, T = V.tolist(), F.tolist()
    if ground: b = len(P); P += [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)]; T += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    tree = BVHTree.FromPolygons(P, T); r = []
    for i in range(n): z = sqrt((i + .5)/n); a = i*2.39996; q = sqrt(1 - z*z); r.append((q*cos(a), q*sin(a), z))
    r = np.array(r)
    for name, s in S.items():
        N, W, C = s['N'], s['V'], s['F']; mid = W[C].mean(1); go = np.zeros_like(W); c = np.zeros(len(W))
        for i in range(3): np.add.at(go, C[:, i], mid - W[C[:, i]]); np.add.at(c, C[:, i], 1)
        go = go/np.maximum(c, 1)[:, None]; L = np.linalg.norm(go, axis=1); start = W + go/np.maximum(L, 1e-9)[:, None]*np.minimum(L*.25, .02)[:, None] + N*.0015; out = np.ones(len(W)); known = {}
        for i in range(len(W)):
            if W[i, 2] < 0: out[i] = .35; continue
            m = N[i]; t = np.cross(m, (0, 0, 1.) if abs(m[2]) < .9 else (1., 0, 0)); t = t/np.linalg.norm(t); u = np.cross(m, t); o = Vector(start[i]); hit = 0.
            for d in (r[:, :1]*t + r[:, 1:2]*u + r[:, 2:]*m).tolist():
                h = tree.ray_cast(o, d, reach)
                if h[0] is not None: hit += 1 - .6*h[3]/reach
            out[i] = 1 - hit/n
        if length:      # both ends the same
            e = {}; key = lambda i: (*np.round(W[i, 1:], 3), *np.round(N[i], 1)); lo, hi = [np.nonzero(np.isclose(W[:, 0], x*length/2, atol=2e-4))[0] for x in (-1, 1)]
            for i in lo: e.setdefault(key(i), []).append(i)
            for j in hi:
                for i in e.get(key(j), ()): out[i] = out[j] = (out[i] + out[j])/2
        dark = .45 if name in ('StreetGoods', 'StreetSigns') else 1. if name in ('StreetScreen',) or name.startswith('Light') else .22; s['ao'] = np.clip(dark + (1 - dark)*out, 0, 1)
    return S


def jpg(a, q=90):
    d = tempfile.mkdtemp(); pictures.save(d, 'p', a, q); p = os.path.join(d, 'p.jpg'); b = open(p, 'rb').read(); os.remove(p); os.rmdir(d); return b


def write(path, pieces, art):
    """pieces: [(name, {material: arrays})]. art: {picture: (colour, orm, normal)}."""
    blob, views, acc, images, textures, mats = bytearray(), [], [], [], [], []
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    seen = {}
    def picture(name, i):
        if (name, i) not in seen: images.append(dict(name=f"Street_{name}_{('color', 'orm', 'normal')[i]}", mimeType='image/jpeg', bufferView=view(jpg(art[name][i])))); textures.append(dict(source=len(images) - 1, sampler=0)); seen[name, i] = len(textures) - 1
        return dict(index=seen[name, i])
    used = [m for m in LOOK if any(m in S for _, S in pieces)]
    for m in used:
        tex, rough, metal, colour, light = LOOK[m]; g = dict(name=m, pbrMetallicRoughness=dict(roughnessFactor=rough, metallicFactor=metal)); q = g['pbrMetallicRoughness']
        if colour: q['baseColorFactor'] = [*colour, 1]
        if tex:
            q['baseColorTexture'] = picture(tex, 0)
            if art[tex][1] is not None: q['metallicRoughnessTexture'] = picture(tex, 1); g['occlusionTexture'] = picture(tex, 1)
            if art[tex][2] is not None: g['normalTexture'] = picture(tex, 2)
        if light: g['emissiveFactor'] = list(light); tex and g.update(emissiveTexture=picture(tex, 0))
        mats.append(g)
    nodes, meshes = [], []
    for name, S in pieces:
        prims = []
        for m in used:
            if m not in S: continue
            s = S[m]; V, N, F = s['V'], s['N'], s['F']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV = s['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]
            col = np.concatenate([np.round(np.clip(s['C']*s['ao'][:, None], 0, 1)*255), np.full((len(P), 1), 255)], 1).astype('u1')
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126), COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(F.astype('<u2').ravel(), 'SCALAR', 5123), material=used.index(m)))
        nodes.append(dict(name=name, mesh=len(meshes))); meshes.append(dict(name=name, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings street-life'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(path)
