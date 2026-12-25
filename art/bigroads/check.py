"""Reads BigRoads.glb again: every shell closed, faces outward, few triangles, sizes as written in bigroads.json."""
from pathlib import Path
import json, sys
import bpy, bmesh
root = Path(__file__).resolve().parent
MOST = {'LampRoadOne': 400, 'LampRoadTwo': 500, 'LampRoadTee': 500, 'LampRoadFour': 1400}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / 'BigRoads.glb'))
want, bad = json.loads((root / 'bigroads.json').read_text()), []
seen = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
if set(seen) != set(want): bad.append(f'pieces differ: {set(seen) ^ set(want)}')
for name, o in seen.items():
    b = bmesh.new(); b.from_mesh(o.data)
    n = sum(len(f.verts) - 2 for f in b.faces)
    if n > MOST.get(name, 150): bad.append(f'{name}: {n} triangles')
    lens = {i for i, s in enumerate(o.material_slots) if s.name.startswith('GlowLamp')}
    box = [[f((o.matrix_world @ v.co)[k] for v in b.verts) for k in range(3)] for f in (min, max)]
    if any(abs(p - q) > .002 for r, s in zip(box, want[name]['bounds']) for p, q in zip(r, s)): bad.append(f'{name}: size {box}')
    # Lenses are single flat faces on a closed belly.
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in lens and name != 'LampRoadFour'], context='FACES')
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
        size = sum(a.co.dot(p.co.cross(q.co)) / 6 for f in shell for a in [f.verts[0]] for p, q in zip(f.verts[1:], list(f.verts)[2:]))
        if size <= 0: bad.append(f'{name}: a shell is inside out ({size:.5f})')
print('\n'.join('FAIL ' + x for x in bad) if bad else f'BIGROADS OK {len(seen)} pieces')
sys.exit(bool(bad))
