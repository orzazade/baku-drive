"""Makes the walls, stairs, screens and fences beside the roads of Baku: one mesh each, all at the origin, in one file, and writes pieces.json.
nice blender -b --factory-startup --python-exit-code 1 -P road-walls/build.py -- out=<folder>/RoadWalls.glb

The shapes are in pieces.py, the tools in stones.py, the pictures in textures/ come from textures.py."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]; sys.dont_write_bytecode = True
import json, struct, time
import numpy as np
from math import cos, sin, tau, sqrt
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import glb, pieces

ORDER = ['RoadAshlar', 'RoadRubble', 'RoadKubik', 'RoadSplit', 'RoadConcrete', 'RoadTrim', 'RoadMetal']
SKY = [(sqrt(1 - z*z)*cos(i*2.399963), sqrt(1 - z*z)*sin(i*2.399963), z) for i, z in enumerate((np.arange(48) + .5)/48)]


def shade(g, reach=1.3):
    """How much sky each corner sees, from rays; what lies under the ground takes the colour of the row at zero."""
    V, F, N = g['V'], g['F'], g['N']; b = [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)]; k = len(V); tree = BVHTree.FromPolygons([tuple(map(float, v)) for v in V] + b, [tuple(map(int, f)) for f in F] + [(k, k + 1, k + 2), (k, k + 2, k + 3)], all_triangles=True)
    mid = np.zeros_like(V); mid[F.ravel()] = np.repeat(V[F].mean(1), 3, 0); out = np.zeros(k); seen = {}
    for part, nearest in ((.04, .03), (.3, 1.), (.6, 1.)):          # a corner alone would darken a whole face when something stands on it
        P = V + (mid - V)*np.minimum(nearest/np.maximum(np.linalg.norm(mid - V, axis=1), 1e-6), part)[:, None]; P[:, 2] = np.maximum(P[:, 2], .02); P += N*.004
        for i in range(k):
            key = (*np.round(P[i], 3), *np.round(N[i], 2))
            if key not in seen:
                n = Vector(N[i]); o = Vector(P[i]); up = Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0)); a = n.cross(up).normalized(); c = n.cross(a); s = 0.; w = 0.
                for x, y, z in SKY: d = a*x + c*y + n*z; h = tree.ray_cast(o, d, reach)[3]; w += z; s += z*(1. if h is None else min(1., (h/reach)**.7))
                seen[key] = s/w
            out[i] += seen[key]/3
    return out


def paint(g, name):
    """Shade, dust and splashes on the corners."""
    z = np.clip(g['V'][:, 2], 0, None); t = np.clip(z/.45, 0, 1); t = t*t*(3 - 2*t); tone = g['C']*(1 - .6*(1 - shade(g))); dirt = np.stack([.84 + .16*t, .80 + .20*t, .74 + .26*t], 1)
    if name.startswith(('Fence', 'Screen', 'Rail')): dirt = 1 - (1 - dirt)*.5
    col = tone[:, None]*dirt
    if name.startswith('RetainRough'):          # the cut stone of the avenue is grey-brown, not sand
        trim = np.zeros(len(col), bool); trim[g['F'][g['K'] != 'RoadRubble'].ravel()] = True; white = (g['UV'][:, 1] > .9) & (g['UV'][:, 1] < .999) & (g['N'][:, 2] < .99); col[trim & ~white] *= (.80, .79, .82)
    return np.clip(col, 0, 1)


def write(out, made):
    blob, views, acc, images, textures, mats, meshes = bytearray(), [], [], [], [], [], []
    def view(b, target=None):
        while len(blob) % 4: blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    def picture(p):
        with open(os.path.join(HERE, 'textures', p + '.jpg'), 'rb') as f: b = f.read()
        images.append(dict(name=p, mimeType='image/jpeg', bufferView=view(b))); textures.append(dict(source=len(images) - 1, sampler=0)); return len(textures) - 1
    for m in ORDER: c, o, n = picture(m + '_color'), picture(m + '_orm'), picture(m + '_normal'); mats.append(dict(name=m, pbrMetallicRoughness=dict(baseColorTexture=dict(index=c), metallicRoughnessTexture=dict(index=o), roughnessFactor=1., metallicFactor=1.), normalTexture=dict(index=n), occlusionTexture=dict(index=o)))
    for name, g in made.items():
        prims = []
        for i, m in enumerate(ORDER):
            f = g['F'][g['K'] == m]
            if not len(f): continue
            used, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); V, N, UV, C = g['V'][used], g['N'][used], g['UV'][used].copy(), g['C'][used]
            row = np.concatenate([np.round(V, 5), np.round(N, 4), np.round(UV, 5), np.round(C*255)], 1); _, first, back = np.unique(row, axis=0, return_index=True, return_inverse=True); back = back.ravel(); order = np.argsort(first); rank = np.empty(len(order), int); rank[order] = np.arange(len(order)); keep = first[order]; f = rank[back][f]; V, N, UV, C = V[keep], N[keep], UV[keep], C[keep]
            P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV[:, 1] = 1 - UV[:, 1]; col = np.concatenate([np.round(C*255), np.full((len(C), 1), 255)], 1).astype('u1')
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126), COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(f.astype('<u4').ravel(), 'SCALAR', 5125), material=i))
        meshes.append(dict(name=name, primitives=prims))
    while len(blob) % 4: blob.append(0)
    doc = dict(asset=dict(version='2.0', generator='baku-buildings build.py'), scene=0, scenes=[dict(nodes=list(range(len(meshes))))], nodes=[dict(name=m['name'], mesh=i) for i, m in enumerate(meshes)], meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(out, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)


def entry(p, g):
    """The line of pieces.json for one piece."""
    V = g['V']; hi = V.max(0); body = V[(V[:, 2] >= -.01) & (V[:, 2] < 1.5)]; body = body if len(body) else V; lo, up = body.min(0), body.max(0); r = lambda x: round(float(x), 3); L = p.info.get('length', p.L); q = lambda *v: [r(x) for x in v]
    e = dict(what=p.info['what'], length=r(L), height=r(hi[2]), depth=r(up[1] - lo[1]), triangles=len(g['F']), materials=sorted(set(g['K'].tolist())))
    if p.name.startswith('Stair') and p.name != 'StairPost': e['hit'] = None
    else:
        w = L or up[0] - lo[0]; e['hit'] = dict(size=q(w, max(up[1] - lo[1], .1), hi[2]), middle=q(0, (up[1] + lo[1])/2, hi[2]/2))
    return dict(e, **{k: v for k, v in p.info.items() if k not in ('what', 'length', 'deep')})


def main():
    t0 = time.time(); opt = glb.options(sys.argv)[1]; out = os.path.abspath(opt['out']); os.makedirs(os.path.dirname(out), exist_ok=True); made, table = {}, {}
    for name, p in pieces.make().items(): g = p.done(); g['C'] = paint(g, name); made[name] = g; table[name] = entry(p, g)
    for n in table:
        v = [m for m in table if m.startswith(n + '_')]
        if v: table[n]['variants'] = v
    write(out, made)
    with open(opt.get('table', os.path.join(HERE, 'pieces.json')), 'w') as f: f.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in table.items()) + '\n}\n')
    for k, v in table.items(): print(f"{k:22s} {v['triangles']:5d} triangles  {v['length']:4.1f} x {v['height']:.2f} x {v['depth']:.2f}")
    print(f"{len(made)} pieces, {sum(v['triangles'] for v in table.values()):,} triangles, {os.path.getsize(out)/1e6:.1f} MB, {time.time() - t0:.0f} s")


main()
