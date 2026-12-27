"""Shade in the corners, pictures, and all pieces in one .glb: one mesh each at the origin."""
import os, io, json, struct, tempfile, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from math import cos, sin, sqrt
import pictures
from pictures import band

# paint -> (picture, roughness, metal, own colour (linear))
LOOK = {'White': ('panel', .32, 0, (.665, .69, .705)), 'Panel': ('panel', .36, 0, (.67, .665, .575)), 'Steel': (None, .42, 0, (.80, .81, .81)), 'Pane': (None, .06, .5, (.42, .47, .50)), 'Floor': ('floor', .75, 0, (.80, .78, .73)), 'Roof': ('roof', .5, 0, (.84, .81, .70)), 'Print': ('print', .6, 0, (1., 1., 1.))}
TILES = {'White': 2., 'Panel': 2., 'Steel': 1., 'Pane': 1., 'Floor': 1.2, 'Roof': 1., 'Print': 1.}


def panel():
    """Painted sheets: nearly even, dust that rain has drawn down from the upper edge, a grey breath along the lower one."""
    n = 512; v = np.linspace(0, 1, n)[:, None]; run = band(n, 6, 90, 3, 1., 14.); cloud = band(n, 1, 6, 4); fine = band(n, 60, 220, 5)
    a = 1 - .035*np.clip(run, 0, 3)*(.35 + .65*v) - .018*cloud*.5 - .006*fine - .06*np.clip((v - .93)/.07, 0, 1) - .05*np.clip((.05 - v)/.05, 0, 1); a = np.clip(a, 0, 1)
    c = np.stack([a, a**1.06, a**1.18], 2); r = np.clip(.9 + .09*cloud*.5 + .05*np.clip(run, 0, 3), .5, 1); return c, pictures.orm(np.ones((n, n)), r)


def floor():
    """Grey granite sheets 60 x 60 cm with thin joints, worn."""
    n = 512; g = .86 + .045*band(n, 60, 230, 7) + .022*band(n, 1, 8, 8); y, x = np.mgrid[:n, :n]/n*2; j = np.minimum(np.minimum(x % 1, 1 - x % 1), np.minimum(y % 1, 1 - y % 1)); g = g*np.where((y.astype(int) + x.astype(int)) % 2, .97, 1.); g = np.where(j < .008, .5, g); g = np.clip(g, 0, 1); return np.stack([g, g*.985, g*.95], 2), pictures.orm(np.ones((n, n)), np.clip(.85 + .1*band(n, 1, 9, 9), .4, 1))


def roof():
    """Milky sheets with fine ribs along the arc, streaks of dust."""
    n = 512; y, x = np.mgrid[:n, :n]/n; a = .965 + .012*np.cos(x*2*np.pi*32) - .022*np.clip(band(n, 2, 26, 10, 1., 5.), 0, 3) - .014*band(n, 1, 5, 11); a = np.clip(a, 0, 1); return np.stack([a, a**1.08, a**1.25], 2), pictures.orm(np.ones((n, n)), np.clip(.9 + .08*band(n, 1, 9, 12), .4, 1))


def print_():
    import prints; return prints.sheet(), None


ART = dict(panel=panel, floor=floor, roof=roof, print=print_)


def shade(S, around=(), n=28, reach=1.4):
    """How much sky and room each corner sees, times its colour. around: neighbours (points, triangles) that keep light out too."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V, F, b = [], [], 0
    for s in S.values(): V.append(s['V']); F.append(s['F'] + b); b += len(s['V'])
    for v, f in around: V.append(v); F.append(f + b); b += len(v)
    tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); r = []
    for i in range(n): z = sqrt((i + .5)/n); a = i*2.39996; q = sqrt(1 - z*z); r.append((q*cos(a), q*sin(a), z))
    r = np.array(r)
    for name, s in S.items():
        if name in ('Pane', 'Print'): s['ao'] = np.ones(len(s['V'])); continue
        N, W, C = s['N'], s['V'], s['F']; mid = W[C].mean(1); go = np.zeros_like(W); c = np.zeros(len(W))
        for i in range(3): np.add.at(go, C[:, i], mid - W[C[:, i]]); np.add.at(c, C[:, i], 1)
        go = go/np.maximum(c, 1)[:, None]; L = np.linalg.norm(go, axis=1); start = W + go/np.maximum(L, 1e-9)[:, None]*np.minimum(L*(.5 if name in ('Floor', 'Roof') else .25), .25 if name in ('Floor', 'Roof') else .03)[:, None] + N*(.03 if name == 'Roof' else .002); out = np.ones(len(W)); done = {}
        for i in range(len(W)):
            k = (*np.round(start[i], 3), *np.round(N[i], 1))
            if k in done: out[i] = done[k]; continue
            m = N[i]; t = np.cross(m, (0, 0, 1.) if abs(m[2]) < .9 else (1., 0, 0)); t = t/np.linalg.norm(t); u = np.cross(m, t); o = Vector(start[i]); hit = 0.
            for d in (r[:, :1]*t + r[:, 1:2]*u + r[:, 2:]*m).tolist():
                h = tree.ray_cast(o, d, reach)
                if h[0] is not None: hit += 1 - .6*h[3]/reach
            out[i] = done[k] = 1 - hit/n
        s['ao'] = np.clip(.55 + .45*out, 0, 1)
    return S


def jpg(a, q=90):
    d = tempfile.mkdtemp(); pictures.save(d, 'p', a, q); p = os.path.join(d, 'p.jpg'); b = open(p, 'rb').read(); os.remove(p); os.rmdir(d); return b


def write(path, pieces):
    """pieces: [(name, {paint: arrays})]."""
    blob, views, acc, images, textures, mats, seen, art = bytearray(), [], [], [], [], [], {}, {}
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    def picture(name, i):
        if (name, i) not in seen: images.append(dict(name=f"Footbridge_{name}_{('color', 'orm')[i]}", mimeType='image/jpeg', bufferView=view(jpg(art[name][i])))); textures.append(dict(source=len(images) - 1, sampler=0)); seen[name, i] = len(textures) - 1
        return dict(index=seen[name, i])
    used = [m for m in LOOK if any(m in S for _, S in pieces)]
    for m in used:
        tex, rough, metal, colour = LOOK[m]; q = dict(roughnessFactor=rough, metallicFactor=metal, baseColorFactor=[*colour, 1]); mats.append(dict(name=m, pbrMetallicRoughness=q))
        if tex:
            if tex not in art: art[tex] = ART[tex]()
            q['baseColorTexture'] = picture(tex, 0)
            if art[tex][1] is not None: q['metallicRoughnessTexture'] = picture(tex, 1)
    nodes, meshes = [], []
    for name, S in pieces:
        prims = []
        for m in used:
            if m not in S: continue
            s = S[m]; V, N, F = s['V'], s['N'], s['F']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV = s['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]; big = len(P) > 65535
            col = np.concatenate([np.round(np.clip(s['C']*s['ao'][:, None], 0, 1)*255), np.full((len(P), 1), 255)], 1).astype('u1')
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126), COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(F.astype('<u4' if big else '<u2').ravel(), 'SCALAR', 5125 if big else 5123), material=used.index(m)))
        nodes.append(dict(name=name, mesh=len(meshes))); meshes.append(dict(name=name, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings footbridges'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(path)
