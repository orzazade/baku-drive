"""Reads every GLB back: size, triangles, materials, ground at 0, and that walls look outward. blender -b --factory-startup --python-exit-code 1 -P check.py"""
import bpy, json, sys
from math import cos, sin, tau
from pathlib import Path
from mathutils import Vector
here = Path(__file__).resolve().parent
items = json.loads((here/'places.json').read_text()); t = json.loads((here/'things.json').read_text())
used = {e['model'] for e in items + t['models']} | {e['kind'] for e in t['lamps'] + t['benches']}
have = {f.stem for f in here.glob('*.glb')}
assert used <= have, used - have
assert len({e['name'] for e in items}) == len(items) == 21
ids = [i for e in items for i in e['replaces']]; assert len(set(ids)) == len(ids)
homes = [e for e in items if any(s in e['name'] for s in ('Slab', 'Pair', 'Single', 'Tower'))]; assert len(homes) == 17
for e in items: assert ('outline' in e) == (e['replaces'][0] > 9000000000)
for e in t['areas']: assert sum(a[1]*b[0] - a[0]*b[1] for a, b in zip(e['outline'], e['outline'][1:] + e['outline'][:1])) > 0 or e.setdefault('turned', True)
failed = []
for name in sorted(have):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(here/(name + '.glb')))
    o, = [q for q in bpy.context.scene.objects if q.type == 'MESH']; me = o.data; me.transform(o.matrix_world); o.matrix_world.identity(); bpy.context.view_layer.update()
    lo, hi = [Vector([f(v.co[i] for v in me.vertices) for i in range(3)]) for f in (min, max)]
    me.calc_loop_triangles(); n = len(me.loop_triangles); size = hi - lo
    wrong = shots = 0; R = max(size.x, size.y)*1.2 + 2; c = (lo + hi)/2
    for i in range(48):
        a = tau*(i + .37)/48; out = Vector((cos(a), sin(a), 0)); side = Vector((-out.y, out.x, 0))
        for j in range(15):
            for k in range(12):
                p = c + out*R + side*size.length*.45*(j - 7)/7.3; p.z = lo.z + size.z*(k + .5)/12
                hit, at, nor, _ = o.ray_cast(p, -out)
                if hit: shots += 1; wrong += nor.dot(-out) > .02
    share = wrong/max(1, shots)
    ok = n <= 60000 and len(me.materials) <= 4 and abs(lo.z) < .02 and share < .012
    if not ok: failed.append(name)
    print(f"CHECK {name:22} {size.x:6.2f} x {size.y:6.2f} x {size.z:6.2f}  {n:6} tris  {len(me.materials)} mats  inside out {100*share:.2f} % of {shots}  {'ok' if ok else 'BAD'}", flush=True)
assert not failed, failed
print('ALL OK')
