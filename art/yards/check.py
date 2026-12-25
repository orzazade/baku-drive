"""Reads Yards.glb again: names, sizes as in yards.json, few triangles, foot at zero, pieces that fit end to end, closed shells, faces outward, pictures and materials within the brief."""
from pathlib import Path
import json, struct, sys
import bpy, bmesh
root = Path(__file__).resolve().parent
NAMES = '''YardGarageA YardGarageB YardGarageC YardLine YardLineEmpty YardSwing YardSlide YardClimber YardSand YardGazebo YardBench YardBeater YardFenceLow YardTyre
GasPipeRun GasPipeGate YardTransformer YardWoodpile'''.split()
MOST = {'YardLine': 2500, 'YardGazebo': 2500}
WIDE = {'YardGarageA': 3.3, 'YardGarageB': 3.3, 'YardGarageC': 3.3, 'YardFenceLow': 2.0, 'GasPipeRun': 4.0, 'GasPipeGate': 5.0}
HIGH = {'YardGarageA': (2.2, 2.6), 'YardGarageB': (2.2, 2.6), 'YardGazebo': (2.5, 2.7), 'YardFenceLow': (.55, .65), 'GasPipeGate': (4.1, 4.3), 'YardTransformer': (3.1, 3.3)}
bad = []
raw = (root / 'Yards.glb').read_bytes()
info = json.loads(raw[20:20 + struct.unpack('<I', raw[12:16])[0]])
if len(info['images']) > 6: bad.append(f"{len(info['images'])} pictures")
for m in info['materials']:
    if m.get('alphaMode', 'OPAQUE') != 'OPAQUE' or m.get('doubleSided') or not m['name'].isalpha(): bad.append(f"material {m['name']}")
for n in info['nodes']:
    if set(n) - {'mesh', 'name'} or info['meshes'][n['mesh']]['name'] != n['name']: bad.append(f'node {n}')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / 'Yards.glb'))
for im in bpy.data.images:
    if im.size[0] and (im.size[0] != im.size[1] or im.size[0] not in (512, 1024, 2048)): bad.append(f'picture {im.name} {tuple(im.size)}')
want, seen = json.loads((root / 'yards.json').read_text()), {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
if set(seen) != set(NAMES) or set(want) != set(NAMES): bad.append(f'pieces differ: {set(seen) ^ set(NAMES)} {set(want) ^ set(NAMES)}')
for name, o in seen.items():
    b = bmesh.new(); b.from_mesh(o.data)
    n = sum(len(f.verts) - 2 for f in b.faces)
    if n > MOST.get(name, 1500) or n != want[name]['triangles']: bad.append(f'{name}: {n} triangles')
    if len(o.material_slots) > 3: bad.append(f'{name}: {len(o.material_slots)} materials')
    if any(not v.link_faces for v in b.verts): bad.append(f'{name}: loose points')
    if any(f.calc_area() < 1e-9 for f in b.faces): bad.append(f'{name}: empty faces')
    lo, hi = [[f((o.matrix_world @ v.co)[k] for v in b.verts) for k in range(3)] for f in (min, max)]
    if any(abs(p - q) > .002 for r, s in zip((lo, hi), want[name]['bounds']) for p, q in zip(r, s)): bad.append(f'{name}: size {lo} {hi}')
    if not -.32 <= lo[2] <= -.05: bad.append(f'{name}: foot at {lo[2]:.3f}')
    if abs(lo[0] + hi[0]) > .02 or abs(lo[1] + hi[1]) > .3: bad.append(f'{name}: not over its middle')
    if name in WIDE and abs(hi[0] - lo[0] - WIDE[name]) > .002: bad.append(f'{name}: {hi[0] - lo[0]:.3f} wide')
    if name in HIGH and not HIGH[name][0] <= hi[2] <= HIGH[name][1]: bad.append(f'{name}: {hi[2]:.3f} high')
    for l in [b.loops.layers.uv.active]:
        for slot, m in enumerate(o.material_slots):
            if not m.name.startswith('YardPaint') and any(not 0 <= k <= 1 for f in b.faces if f.material_index == slot for p in f.loops for k in p[l].uv): bad.append(f'{name}: picture runs over its edge')
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    loose = [e for e in b.edges if len(e.link_faces) % 2]
    if loose: bad.append(f'{name}: {len(loose)} open edges')
    todo = set(b.faces)
    while todo:
        shell, stack = [], [todo.pop()]
        while stack:
            f = stack.pop(); shell.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in todo: todo.remove(g); stack.append(g)
        at = shell[0].verts[0].co.copy()
        size = sum((a.co - at).dot((p.co - at).cross(q.co - at)) / 6 for f in shell for a in [f.verts[0]] for p, q in zip(f.verts[1:], list(f.verts)[2:]))
        if size <= 0: bad.append(f'{name}: a shell is inside out ({size:.7f}) at {tuple(round(k, 2) for k in at)}')
        if any(len(e.link_loops) == 2 and e.link_loops[0].vert == e.link_loops[1].vert for f in shell for e in f.edges): bad.append(f'{name}: neighbour faces look to opposite sides at {tuple(round(k, 2) for k in at)}')
ends = lambda name, s: sorted((round(v.co.y, 3), round(v.co.z, 3)) for v in seen[name].data.vertices if abs(v.co.x - s * WIDE[name] / 2) < 1e-4)
def meet(p, q): return p and q and all(min(abs(a - c) + abs(b - d) for c, d in y) < .002 for x, y in ((p, q), (q, p)) for a, b in x)
if not all(meet(ends('GasPipeRun', 1), ends(k, s)) for k in ('GasPipeRun', 'GasPipeGate') for s in (-1, 1)): bad.append('gas pipes do not meet')
if not meet(ends('YardFenceLow', 1), ends('YardFenceLow', -1)): bad.append('fence does not meet')
print('\n'.join('FAIL ' + x for x in bad) if bad else f'YARDS OK {len(seen)} pieces, {sum(v["triangles"] for v in want.values())} triangles')
sys.exit(bool(bad))
