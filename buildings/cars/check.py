"""Proof of Cars.glb: the file itself and what Blender reads from it. blender -b --factory-startup --python-exit-code 1 -P check.py [-- Cars.glb]
only=Name,Name looks at a file that `build.py -- only=...` made with just these; it ends with PART OK, which proves nothing about the rest."""
import bpy, json, re, struct, sys, zlib
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
import letters, models, police
extra = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
path = next((Path(a) for a in extra if a.endswith('.glb')), root / 'Cars.glb')
group = next((a[6:] for a in extra if a.startswith('group=')), {'SportsCars': 'sports', 'SovietCars': 'soviet'}.get(path.stem, 'cars'))
assert group in ('cars', 'sports', 'soviet')
spec = json.loads((root / (group + '.json')).read_text())
pieces = spec['pieces']
errors = []


def need(ok, *what):
    if not ok: errors.append(what)


FIRST = 'SovietSaloon SovietSaloonOld BigSaloon SmallSaloon ModernSaloon Offroader Crossover Van LondonTaxi CityBus'.split()
if group == 'cars':
    need(set(FIRST) <= set(pieces) and len(pieces) >= 25, 'a city car is gone')
else:
    need(len(pieces) >= 8, 'group too small')
    need(all(d['places'] == next(iter(pieces.values()))['places'] for d in pieces.values()), 'inconsistent fleet share')
    for name, d in pieces.items():
        drive = d['driving']
        need(drive['drive'] in ('front', 'rear', 'all') and drive['soundFamily'], name, 'drive')
        need(min(drive[k] for k in ('massKg','powerPS','topSpeedKmh')) > 0, name, 'performance')
        need(drive['zeroTo100S'] is None if drive['topSpeedKmh'] < 100 else drive['zeroTo100S'] > 0, name, 'acceleration')
        need(set(d['places']) == {'yards','outer','seafront','hotels','malls','street'} and
             all(0 <= x <= 100 for x in d['places'].values()), name, 'places')
        need(len(d['wheels']) in (4, 6), name, 'wheels')
plates = [d['plate'] for d in pieces.values() if 'plate' in d]
need(len(set(plates)) == len(plates) and all(re.fullmatch(r'10-(?:[QW][A-Z]|[A-Z][QW])-\d{3}', p) for p in plates), 'plates')
POLICE = ['PoliceSaloon', 'PoliceCrossover'] if group == 'cars' else []
LIGHTS = ['BeaconRed', 'BeaconBlue']
need({n for n in pieces if n.startswith('Police')} == set(POLICE) == {n for n, d in pieces.items() if 'beacons' in d}, 'police names')
need(abs(sum(d['parkedPercent'] for d in pieces.values()) - 100) < 1e-6, 'shares', sum(d['parkedPercent'] for d in pieces.values()))
for n, d in pieces.items():
    need({'length', 'width', 'height', 'parkedPercent', 'halfPavement'} <= set(d), n, 'keys')
    need(isinstance(d['halfPavement'], bool) and 0 <= d['parkedPercent'] <= 100, n, 'values')
need(len(spec['colours']) == 12 and sum(c['weight'] for c in spec['colours']) == 100, 'paints')
need(all(len(c['srgb']) == 3 and all(0 <= k <= 255 for k in c['srgb']) for c in spec['colours']), 'paints')

part = next((a[5:].split(',') for a in extra if a.startswith('only=')), None)
if part: pieces = {n: pieces[n] for n in part}
buf = path.read_bytes()
# GitHub takes no larger file. A game that puts two groups into one file of its own may ask for more: limit=130.
need(len(buf) <= float(next((a[6:] for a in extra if a.startswith('limit=')), 100)) * 1e6, 'file too big', len(buf))
size = struct.unpack_from('<I', buf, 12)[0]
doc = json.loads(buf[20:20 + size])
need({o['name'] for o in doc['nodes']} == set(pieces) and len(doc['nodes']) == len(doc['meshes']) == len(pieces), 'names')
need(set(doc['scenes'][0]['nodes']) == set(range(len(pieces))), 'scene')
need(not {'KHR_draco_mesh_compression', 'EXT_meshopt_compression'} & set(doc.get('extensionsUsed', [])), 'packed mesh')
for m in doc['materials']:
    pbr = m['pbrMetallicRoughness']
    glazing = m['name'] == 'Fittings'
    need(m['name'].isalpha() and m.get('alphaMode', 'OPAQUE') == ('BLEND' if glazing else 'OPAQUE') and pbr['baseColorFactor'][3] == 1 and bool(m.get('doubleSided')) == glazing, m['name'], 'glazing mode')
    need(pbr['baseColorTexture']['index'] == 0 and pbr['metallicRoughnessTexture']['index'] == 1 and m['occlusionTexture']['index'] == 1, m['name'], 'maps')
    need(max(m.get('emissiveFactor', [0])) == 0 and 'emissiveTexture' not in m, m['name'], 'shines by itself')
    if m['name'] in ('TintPaint', 'Fittings', *LIGHTS): need(min(pbr['baseColorFactor']) == 1, m['name'], 'must be white')
need(len(doc['images']) == len(doc['textures']) == 2, 'maps')
for im in doc['images']:
    a = 28 + size + doc['bufferViews'][im['bufferView']]['byteOffset']
    need(buf[a:a + 8] == b'\x89PNG\r\n\x1a\n' and max(struct.unpack_from('>II', buf, a + 16)) <= 4096, 'picture size')


def array(i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    kind, n = {5126: ('<f4', 4), 5125: ('<u4', 4), 5123: ('<u2', 2)}[a['componentType']]
    return np.frombuffer(buf, kind, v['byteLength'] // n, size + 28 + v['byteOffset']).reshape(a['count'], -1)


def colours():
    """The colour map as numbers; the file writes every row as the difference to the row above."""
    v = doc['bufferViews'][doc['images'][0]['bufferView']]
    a = 28 + size + v['byteOffset']
    end, a, raw = a + v['byteLength'], a + 8, b''
    while a < end:
        n, kind = struct.unpack_from('>I4s', buf, a)
        if kind == b'IHDR': w, h = struct.unpack_from('>II', buf, a + 8)
        if kind == b'IDAT': raw += buf[a + 8:a + 8 + n]
        a += 12 + n
    rows = np.frombuffer(zlib.decompress(raw), np.uint8).reshape(h, -1)
    assert set(rows[1:, 0]) == {2} and rows[0, 0] in (0, 2)
    return np.cumsum(rows[:, 1:], 0, dtype=np.uint8).reshape(h, w, 4)


def lights(name, prims, tree):
    """Every lens of the light bar: where cars.json says, dark, clear of the others, open to the outside."""
    said = pieces[name]['beacons']
    need(list(said) == LIGHTS, name, 'beacons in cars.json')
    side = {}
    for what, (pos, nor, tex, ids) in zip(LIGHTS, prims):
        real, told = np.array(police.middles(pos, ids)), np.array(said.get(what, []), float).reshape(-1, 3)
        need(len(real) == len(told) and len(real) >= 5, name, what, len(real), 'lenses in the mesh,', len(told), 'in cars.json')
        far = np.linalg.norm(real[:, None] - told[None], axis=2) if len(told) else np.full((len(real), 1), 9.)
        need(far.min(1).max() < .005 and far.min(0).max() < .005, name, what, 'a lens is not where cars.json has it', round(float(max(far.min(1).max(), far.min(0).max())), 3), 'm')
        need(len(set(np.sign(real[:, 0]))) == 1, name, what, 'on both sides of the car')
        side[what] = np.sign(real[0, 0])
        need(real[:, 2].min() > pos[:, 2].max() - .10 and pos[:, 2].max() > pieces[name]['height'] - .12, name, what, 'not on the roof')
        shade = picture[tuple((tex[:, ::-1] * 4096).astype(int).clip(0, 4095).T)].astype(float)
        need(shade.mean() < 90, name, what, 'is not dark when off', round(shade.mean()))
        need(shade.mean(0).argmax() == (0 if what == 'BeaconRed' else 2), name, what, 'has the wrong colour', shade.mean(0).round())
        for m in real:
            # From one metre outside, the lens is the first thing the eye meets.
            out = np.array([np.sign(m[0]), 0, 0]) if abs(m[0]) > abs(real[:, 0]).max() - .05 else np.array([0, np.sign(m[1] - real[:, 1].mean()), 0])
            p = tree.ray_cast(m + out, -out)[0]
            need(p is not None and np.linalg.norm(np.array(p) - m) < .02, name, what, 'a lens is covered', m.round(2))
    need(side['BeaconRed'] == -side['BeaconBlue'], name, 'red and blue on one side')
    # The small parts of the bar slip through the wide net below, so it is looked at closely: no back of a face from anywhere round it.
    every = np.vstack([p[0] for p in prims])
    lo, hi = every.min(0), every.max(0)
    wrong = seen = 0
    for a in np.radians(np.arange(0, 360, 20)):
        for fall in (.02, .25, .7):
            r = np.array([np.cos(a), np.sin(a), -fall]); r /= np.linalg.norm(r)
            for t in np.random.default_rng(5).uniform(lo, hi, (400, 3)):
                p, n, _, _ = tree.ray_cast(t - r * 1.5, r)
                if p is None or p[2] < lo[2]: continue
                seen += 1; wrong += n.dot(r) > .02
    need(seen > 5000 and wrong == 0, name, 'back of a face at the light bar', wrong, 'of', seen)


def writing(name, pos, tex, ids):
    """Looks at the paint from outside, as somebody who reads it, and compares with the text the right way round and mirrored."""
    tree = BVHTree.FromPolygons(pos.tolist(), ids.tolist(), all_triangles=True)
    k = police.MODELS[name][1]()['police']
    todo = []
    for side in (1, -1):
        for text, y, z, high, wide in k['words']: todo.append((text, (side, 0, 0), (side * 2, y, z), high, 'narrow', wide, 1))
        for text, y, z, high, wide in k['low']: todo.append((text, (side, 0, 0), (side * 2, y, z), high, 'broad', wide, -1))
    for where, text, at, high, wide, face in k['lids']:
        at, x = at if isinstance(at, tuple) else (at, 0)
        out, foot = dict(bonnet=((0, 0, 1), (x, at, 3)), boot=((0, 0, 1), (x, at, 3)), tail=((0, 1, 0), (x, 4, at)))[where]
        todo.append((text, out, foot, high, face, wide, -1, (0, -1, 0) if where == 'boot' else (0, 1, 0)))
    for text, out, foot, high, face, wide, light, *top in todo:
        out, foot = np.array(out, float), np.array(foot, float)
        up = np.array(top[0] if top and out[2] else (0, 0, 1), float)
        right = np.cross(up, out)                               # what lies to the right of somebody who looks against `out`
        half, dot = letters.length(text, high, face, wide) / 2 + .03, high / 26
        u, v = np.meshgrid(np.arange(-half, half, dot), np.arange(high * 1.25, -high * .25, -dot))
        seen = np.zeros(u.shape)
        for i in np.ndindex(u.shape):
            p, _, t, _ = tree.ray_cast(foot + right * u[i] + up * v[i], -out)
            if p is None: continue
            a, b, c = pos[ids[t]].astype(float)
            e, f, g = b - a, c - a, np.array(p) - a
            m = np.array([[e @ e, e @ f], [e @ f, f @ f]]); s, r = np.linalg.solve(m, [g @ e, g @ f])
            q = tex[ids[t]].astype(float)
            x, y = ((q[0] + (q[1] - q[0]) * s + (q[2] - q[0]) * r) * 4096).astype(int).clip(0, 4095)
            seen[i] = picture[y, x].mean() * light

        plain = letters.ink(u, v, text, 0, 0, high, face, wide)

        def like(a):
            """Best match while the text slides up to 3 cm along and 1 cm up or down."""
            m, n = int(.03 / dot) + 1, int(.01 / dot) + 1
            return max(float(np.corrcoef(a.ravel(), np.roll(plain, (j, i), (0, 1)).ravel())[0, 1]) for i in range(-m, m + 1) for j in range(-n, n + 1))
        right_way, mirrored = like(seen), like(seen[:, ::-1])
        need(right_way > .72 and right_way > mirrored + .15, name, repr(text), 'cannot be read', 'on the side' if out[0] else 'in the middle', out.astype(int).tolist(), round(right_way, 2), 'mirrored', round(mirrored, 2))
        print(f"    {text:20s} seen against {out.astype(int).tolist()}: {right_way:.2f}, mirrored {mirrored:.2f}")


rgba = colours()
picture = rgba[:, :, :3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(path))
objects = {o.name: o for o in bpy.context.selected_objects}
need(objects.keys() == pieces.keys(), 'objects')
total = 0
mid_bus = -.026
for node in doc['nodes']:
    name = node['name']
    mesh = doc['meshes'][node['mesh']]
    need(set(node) == {'name', 'mesh'} and name == mesh['name'], name, 'node')
    o, dim = objects[name], pieces[name]
    paint = {'LondonTaxi': 'CabPurple', 'CityBus': 'TransitRed'}.get(name, 'TintPaint')
    need([doc['materials'][p['material']]['name'] for p in mesh['primitives']] == [paint, 'Fittings'] + LIGHTS * (name in POLICE), name, 'materials')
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
    fit = mesh['primitives'][1]['attributes']
    uv = array(fit['TEXCOORD_0'])
    alpha = rgba[tuple((uv[:, ::-1] * 4096).astype(int).clip(0, 4095).T) + (3,)]
    fitpos = array(fit['POSITION'])
    need(np.count_nonzero((alpha == 62) | (alpha == 64)) > 25, name, 'no transparent windscreen')
    if name != 'Roadster':
        for side in (1, -1):
            need(np.count_nonzero(((alpha == 72) | (alpha == 74)) & (fitpos[:, 0] * side > .4)) > 20, name, 'side glass', side)
    dots = (alpha > 76) & (alpha < 230)
    need(not dots.any(), name, 'neither glass nor solid, dots in the game', np.unique(alpha[dots]))
    need(np.count_nonzero((alpha == 255) & (abs(fitpos[:, 0]) < dim['width'] * .32) &
                          (abs(fitpos[:, 2]) < dim['length'] * .45) & (fitpos[:, 1] > .65)) > 500, name, 'no cabin')
    for wheel in dim.get('wheels', []):
        x, y, z = wheel['centre']
        radius, width = wheel['radius'], wheel['width']
        near = xyz[(abs(xyz[:, 0] - x) < width / 2 + .002) & (xyz[:, 2] < .005) & (abs(xyz[:, 1] - y) < .06)]
        need(0 < wheel['rimRadius'] < radius and abs(z - radius) < .002 and len(near) > 3, name, 'tyre', wheel)
        if len(near):
            need(np.ptp(near[:, 0]) > .33 * width and abs(np.mean(near[:, 1]) - y) < .03, name, 'contact patch', wheel)
    total += count
    lo, hi = xyz.min(0), xyz.max(0)
    print(f"{name:17s}{count:8d} triangles {bytes_ / 1e6:5.1f} MB  {hi[1] - lo[1]:.2f} x {hi[0] - lo[0]:.2f} x {hi[2]:.2f} m", flush=True)
    want = np.array([dim['width'] / 2, dim['length'] / 2, dim['height']])
    need(np.allclose(hi, want, atol=.002) and np.allclose(lo, -want * [1, 1, 0], atol=.002), name, 'size or origin', lo, hi)
    need(15000 <= count < 200000, name, 'triangles', count)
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
    wrong = seen = side = paint = 0
    where = None
    fitting = {j for j, s in enumerate(o.material_slots) if s.material.name.split('.')[0] == 'Fittings'}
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
                        if i == 0 and not slant: side += 1; paint += o.data.loop_triangles[k].material_index not in fitting
                        if n.dot(r) > .02: wrong += 1; where = tuple(round(x, 3) for x in p)
    need(wrong <= seen * .003, name, 'inside seen from outside', wrong, 'of', seen, where)
    # A region that is not closed lets black plastic or the tile of a lamp run over the whole body.
    need(paint >= side * (.10 if name in ('SmallLorry', 'FarmLorry') else .35), name, 'too little paint seen from the side', paint, 'of', side)
    if name in POLICE and len(mesh['primitives']) == 4:
        own = []
        for p in mesh['primitives']:
            pos, nor, tex = (array(p['attributes'][w]) for w in ('POSITION', 'NORMAL', 'TEXCOORD_0'))
            own.append((np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], -1), nor, tex, array(p['indices']).reshape(-1, 3)))
        lights(name, own[2:], tree)
        writing(name, own[0][0], own[0][2], own[0][3])
print(len(pieces), 'vehicles', total, 'triangles', round(len(buf) / 1e6, 1), 'MB')
for e in errors: print('WRONG', *e)
assert not errors
print('PART OK' if part else 'CARS OK')
