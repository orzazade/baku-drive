"""Makes all fountains in one file, one mesh each, and pieces.json, places.json, ground.json.
nice blender -b --factory-startup --python-exit-code 1 -P fountains/build.py -- out=<folder>/Fountains.glb [only=Name,Name] [quick]
only= and quick (no shade in the corners) are for trials and write no tables."""
import sys, os, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import bpy
import numpy as np
import glb, stones, known, plain, places, masonry
from pictures import save
import tempfile
a, o = glb.options(sys.argv); quick = 'quick' in a; only = set(o['only'].split(',')) if 'only' in o else None
AIR = ('Water', 'Jet', 'Foam')
LOOK = {'Granite': 0, 'Limestone': 0, 'Marble': 0, 'Bronze': 0, 'Mosaic': 0, 'Steel': (.06, 1.), 'Water': (.03, 0.), 'Jet': (.25, 0.), 'Foam': (.6, 0.)}


def shade(P):
    """How much sky each corner of stone and metal sees; all pieces at once, each on its own ground."""
    S = {}; w = 14; side = [150.*(i % 7) for i in range(len(P))]
    for i, (p, d) in enumerate(P):
        for m, s in d.items():
            if m in AIR: continue
            S[i, m] = dict(V=s['V'] + [side[i], 150.*(i // 7), 0], N=s['N'], F=s['F'])
        x, y = side[i], 150.*(i // 7); S[i, 'ground'] = dict(V=np.array([(x - 60, y - 60, -.001), (x + 60, y - 60, -.001), (x + 60, y + 60, -.001), (x - 60, y + 60, -.001)], float), N=np.tile([0, 0, 1.], (4, 1)), F=np.array([(0, 1, 2), (0, 2, 3)]))
    A = glb.shade(S, reach=1.6, samples=32)
    for i, (p, d) in enumerate(P):
        for m, s in d.items():
            if m not in AIR: q = A[i, m]; s['C'] = s['C']*np.where(s['V'][:, 2] < -.002, .4, .30 + .70*np.clip(q*1.05, 0, 1))[:, None]*(1 - .12*np.clip((.12 - s['V'][:, 2])/.12, 0, 1))[:, None]


def write(path, P, art):
    blob, views, acc, images, tex, mats = bytearray(), [], [], [], [], []; tmp = tempfile.mkdtemp()
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    def picture(n, i): q = f'{n}_{("color", "orm", "normal")[i]}'; save(tmp, q, art[n][i], 88 if i < 2 else 92); images.append(dict(name=f'Fountain_{q}', mimeType='image/jpeg', bufferView=view(open(os.path.join(tmp, q + '.jpg'), 'rb').read()))); os.remove(os.path.join(tmp, q + '.jpg')); tex.append(dict(source=len(images) - 1, sampler=0)); return dict(index=len(tex) - 1)
    used = [m for m in LOOK if any(m in d for _, d in P)]
    for m in used:
        g = dict(name=m, pbrMetallicRoughness={}); q = g['pbrMetallicRoughness']
        if m in art and art[m][0] is not None: q['baseColorTexture'] = picture(m, 0); q['metallicRoughnessTexture'] = picture(m, 1); g['occlusionTexture'] = q['metallicRoughnessTexture']; g['normalTexture'] = picture(m, 2)
        else: q['roughnessFactor'], q['metallicFactor'] = LOOK[m]
        if m == 'Water': g['normalTexture'] = dict(**picture(m, 2), scale=.35); q['baseColorFactor'] = [.10, .16, .15, 1]
        if m in ('Jet', 'Foam'): g['doubleSided'] = True; g['alphaMode'] = 'BLEND'
        mats.append(g)
    os.rmdir(tmp); meshes = []
    for p, d in P:
        prims = []
        for m in used:
            if m not in d: continue
            s = d[m]; R = lambda A: np.stack([A[:, 0], A[:, 2], -A[:, 1]], 1).astype('<f4'); V, N = R(s['V']), R(s['N']); uv = np.stack([s['UV'][:, 0], (1 - s['UV'][:, 1]) if m not in ('Jet', 'Foam') else s['UV'][:, 1]], 1); F = s['F']; t = V[F]
            F = F[~((t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1))]; k, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); V, N = V[k], N[k]
            at = dict(POSITION=accessor(V, 'VEC3', 5126, min=V.min(0).tolist(), max=V.max(0).tolist()), NORMAL=accessor(N, 'VEC3', 5126), TEXCOORD_0=accessor(uv[k].astype('<f4'), 'VEC2', 5126))
            if m in ('Jet', 'Foam'): at['TEXCOORD_1'] = accessor(s['UV2'][k].astype('<f4'), 'VEC2', 5126)
            c = np.concatenate([np.round(np.clip(s['C'][k], 0, 1)*65535), np.full((len(k), 1), 65535)], 1).astype('<u2'); at['COLOR_0'] = accessor(c, 'VEC4', 5123, normalized=True)
            prims.append(dict(attributes=at, indices=accessor(F.astype('<u4').ravel(), 'SCALAR', 5125), material=used.index(m)))
        meshes.append(dict(name=p.name, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings build.py'), scene=0, scenes=[dict(nodes=list(range(len(P))))], nodes=[dict(name=m['name'], mesh=i) for i, m in enumerate(meshes)], meshes=meshes, materials=mats, textures=tex, images=images, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'wb') as f: f.write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(blob), len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)


P = []
for f in known.ALL + plain.ALL: 
    if only:
        n = f.__name__
        if n == '<lambda>' and not any(x.startswith(('Round', 'Long', 'Sunk')) for x in only): continue
    p = f()
    if not only or p.name in only: P.append((p, p.done()))
table = []
for p, d in P:
    V = np.concatenate([s['V'] for m, s in d.items() if m != 'Jet']); J_ = d.get('Jet'); lo, hi = V.min(0), V.max(0); top = max(hi[2], J_['V'][:, 2].max() if J_ else hi[2]); n = {m: len(s['F']) for m, s in d.items()}
    hit = p.hit if p.hit != 'auto' else dict(middle=[round(float((lo[0] + hi[0])/2), 2), round(float((lo[1] + hi[1])/2), 2), round(float(hi[2]/2), 2)], size=[round(float(hi[0] - lo[0]), 2), round(float(hi[1] - lo[1]), 2), round(float(hi[2]), 2)])
    table.append(dict(name=p.name, what=p.what, kind=p.kind, **({'length': p.length} if p.length else {}), size={a: [round(float(lo[i]), 3), round(float(hi[i]), 3)] for i, a in enumerate('xyz')}, water_top=round(float(top), 2), triangles=sum(n.values()), jet_triangles=n.get('Jet', 0), limit=p.limit, materials=[m for m in LOOK if m in d], hit=hit)); print(f"{p.name:24s} {sum(n.values()):7d} triangles, jet {n.get('Jet', 0):5d}, {hi[0] - lo[0]:.1f} x {hi[1] - lo[1]:.1f}, stone up to {hi[2]:.2f}, water up to {top:.2f}")
if not quick: shade(P)
art = stones.all_(); write(o['out'], P, art); print('written', o['out'], round(os.path.getsize(o['out'])/1e6, 1), 'MB,', sum(t['triangles'] for t in table), 'triangles,', len(P), 'pieces')
json.dump(table, open(os.path.splitext(o['out'])[0] + '.json', 'w'))
if not only and not quick:
    dump = lambda n, L: open(os.path.join(HERE, n), 'w', newline='\n').write('[\n' + ',\n'.join(' ' + json.dumps(x, ensure_ascii=False) for x in L) + '\n]\n'); dump('pieces.json', table); dump('places.json', places.PLACES); json.dump(places.GROUND, open(os.path.join(HERE, 'ground.json'), 'w'), indent=1); print('tables written')
