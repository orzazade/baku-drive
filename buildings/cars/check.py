"""Proof of Cars.glb: the file itself and what Blender reads from it. blender -b --factory-startup --python-exit-code 1 -P check.py [-- Cars.glb]"""
import bpy, json, struct, sys
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
root = Path(__file__).resolve().parent
extra = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
path = next((Path(a) for a in extra if a.endswith('.glb')), root / 'Cars.glb')
spec = json.loads((root / 'cars.json').read_text())
pieces = spec['pieces']
errors = []


def need(ok, *what):
    if not ok: errors.append(what)


FIRST = 'SovietSaloon SovietSaloonOld BigSaloon SmallSaloon ModernSaloon Offroader Crossover Van LondonTaxi CityBus'.split()
need(set(FIRST) <= set(pieces), 'a first name is gone')
need(abs(sum(d['parkedPercent'] for d in pieces.values()) - 100) < 1e-6, 'shares', sum(d['parkedPercent'] for d in pieces.values()))
for n, d in pieces.items():
    need({'length', 'width', 'height', 'parkedPercent', 'halfPavement'} <= set(d), n, 'keys')
    need(isinstance(d['halfPavement'], bool) and 0 <= d['parkedPercent'] <= 100, n, 'values')
need(len(spec['colours']) == 12 and sum(c['weight'] for c in spec['colours']) == 100, 'paints')
need(all(len(c['srgb']) == 3 and all(0 <= k <= 255 for k in c['srgb']) for c in spec['colours']), 'paints')

buf = path.read_bytes()
need(len(buf) <= 100e6, 'file too big', len(buf))
size = struct.unpack_from('<I', buf, 12)[0]
doc = json.loads(buf[20:20 + size])
need({o['name'] for o in doc['nodes']} == set(pieces) and len(doc['nodes']) == len(doc['meshes']) == len(pieces), 'names')
need(set(doc['scenes'][0]['nodes']) == set(range(len(pieces))), 'scene')
need(not {'KHR_draco_mesh_compression', 'EXT_meshopt_compression'} & set(doc.get('extensionsUsed', [])), 'packed mesh')
for m in doc['materials']:
    pbr = m['pbrMetallicRoughness']
    need(m['name'].isalpha() and m.get('alphaMode', 'OPAQUE') == 'OPAQUE' and pbr['baseColorFactor'][3] == 1 and not m.get('doubleSided'), m['name'], 'see-through or two-sided')
    need(pbr['baseColorTexture']['index'] == 0 and pbr['metallicRoughnessTexture']['index'] == 1 and m['occlusionTexture']['index'] == 1, m['name'], 'maps')
    if m['name'] in ('TintPaint', 'Fittings'): need(min(pbr['baseColorFactor']) == 1, m['name'], 'must be white')
need(len(doc['images']) == len(doc['textures']) == 2, 'maps')
for im in doc['images']:
    a = 28 + size + doc['bufferViews'][im['bufferView']]['byteOffset']
    need(buf[a:a + 8] == b'\x89PNG\r\n\x1a\n' and max(struct.unpack_from('>II', buf, a + 16)) <= 4096, 'picture size')


def array(i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    kind, n = {5126: ('<f4', 4), 5125: ('<u4', 4), 5123: ('<u2', 2)}[a['componentType']]
    return np.frombuffer(buf, kind, v['byteLength'] // n, size + 28 + v['byteOffset']).reshape(a['count'], -1)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(path))
objects = {o.name: o for o in bpy.context.selected_objects}
need(objects.keys() == pieces.keys(), 'objects')
total = 0
mid_bus = -.026
plates = {}
for node in doc['nodes']:
    name = node['name']
    mesh = doc['meshes'][node['mesh']]
    need(set(node) == {'name', 'mesh'} and name == mesh['name'], name, 'node')
    o, dim = objects[name], pieces[name]
    paint = {'LondonTaxi': 'CabPurple', 'CityBus': 'TransitRed'}.get(name, 'TintPaint')
    need([doc['materials'][p['material']]['name'] for p in mesh['primitives']] == [paint, 'Fittings'], name, 'materials')
    xyz = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', xyz); xyz = xyz.reshape(-1, 3)
    count, bytes_ = 0, 0
    for p in mesh['primitives']:
        at = p['attributes']
        pos, nor, tex, ids = array(at['POSITION']), array(at['NORMAL']), array(at['TEXCOORD_0']), array(p['indices']).reshape(-1, 3)
        count += len(ids); bytes_ += pos.nbytes + nor.nbytes + tex.nbytes + ids.nbytes
        need(np.isfinite(pos).all() and tex.min() >= 0 and tex.max() <= 1, name, 'numbers')
        need(np.allclose(np.linalg.norm(nor, axis=1), 1, atol=.001), name, 'normals')
        need(len(np.unique(ids)) == len(pos), name, 'loose points')
        a = pos[ids].astype(float)
        n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
        need(np.linalg.norm(n, axis=1).min() > 1e-10, name, 'empty triangles')
        d = (n * nor[ids].mean(1)).sum(1)
        need(d.min() > 0, name, 'triangles that look the wrong way', int((d <= 0).sum()))
        # Two faces in one place flicker.
        key = np.sort(np.unique(pos.round(5), axis=0, return_inverse=True)[1].reshape(-1)[ids], axis=1)
        twins = len(key) - len(np.unique(key, axis=0))
        need(twins == 0, name, 'doubled triangles', twins)
    total += count
    lo, hi = xyz.min(0), xyz.max(0)
    print(f"{name:17s}{count:8d} triangles {bytes_ / 1e6:5.1f} MB  {hi[1] - lo[1]:.2f} x {hi[0] - lo[0]:.2f} x {hi[2]:.2f} m", flush=True)
    want = np.array([dim['width'] / 2, dim['length'] / 2, dim['height']])
    need(np.allclose(hi, want, atol=.002) and np.allclose(lo, -want * [1, 1, 0], atol=.002), name, 'size or origin', lo, hi)
    need(15000 <= count <= (250000 if name == 'CityBus' else 200000), name, 'triangles', count)
    foot = xyz[xyz[:, 2] < .0012]
    need(all(np.any((foot[:, 0] * i > .2) & (foot[:, 1] * j > .5)) for i in (-1, 1) for j in (-1, 1)), name, 'a wheel hangs in the air')
    if name == 'CityBus':
        # Three double doors on the right, which is -X when one looks along -Y; none on the left.
        for y in (-4.74, -.52, 4.60):
            y -= mid_bus
            on = lambda s: np.any((xyz[:, 0] * s > 1.31) & (xyz[:, 0] * s < 1.36) & (abs(xyz[:, 1] - y) < .5) & (xyz[:, 2] > .9) & (xyz[:, 2] < 2.1), axis=0)
            need(on(-1) and not on(1), name, 'doors on the wrong side', round(y, 2))
    # Looked at from six sides, slanted ones too, the first thing one meets must face the eye.
    tris = np.empty(len(o.data.loop_triangles) * 3, 'i'); o.data.loop_triangles.foreach_get('vertices', tris)
    tree = BVHTree.FromPolygons(xyz.tolist(), tris.reshape(-1, 3).tolist(), all_triangles=True)
    wrong = seen = 0
    where = None
    for i in range(3):
        for s in (-1, 1):
            if i == 2 and s < 0: continue
            for slant in (0, .35, -.35):
                for a in np.linspace(-.97, .97, 31):
                    for b in np.linspace(-.97, .97, 21):
                        q = np.zeros(3); q[i] = s * 3; q[(i + 1) % 3] = a; q[(i + 2) % 3] = b
                        q[2] = (q[2] + 1) / 2 if i != 2 else q[2]
                        r = np.zeros(3); r[i] = -s; r[(i + 1) % 3 if i != 2 else 0] = slant
                        start = q * want; start[(i + 1) % 3 if i != 2 else 0] -= slant * (abs(q[i]) - 1) * want[i]
                        p, n, k, _ = tree.ray_cast(start, r)
                        if p is None: continue
                        seen += 1
                        if n.dot(r) > .02: wrong += 1; where = tuple(round(x, 3) for x in p)
    need(wrong <= seen * .003, name, 'inside seen from outside', wrong, 'of', seen, where)
print(len(pieces), 'vehicles', total, 'triangles', round(len(buf) / 1e6, 1), 'MB')
for e in errors: print('WRONG', *e)
assert not errors
print('CARS OK')
