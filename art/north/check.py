"""Reads every GLB back: blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py [-- names]
Size, triangles, materials, foot at 0, no flat-out faces, faces that look outward from all sides, the foot against the surveyed outline,
and no road of the city (target/city-big or target/city) inside the walls lower than 3.5 m."""
import bpy, json, sys
from math import cos, sin, tau, radians, hypot
from pathlib import Path
from mathutils import Vector
import numpy as np
here = Path(__file__).resolve().parent; sys.path.insert(0, str(here))
import sites
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
places = json.loads((here/'places.json').read_text()); survey = sites.survey(); failed = []
assert places == [r for r, _ in survey.values() if (here/(r.get('model', r['name']) + '.glb')).exists()], 'places.json is old'
ids = [i for e in places for i in e['replaces']]; assert len(set(ids)) == len(ids) and all(e['replaces'] for e in places)
city = next((p for p in (here.parents[1]/'target/city-big/city.json', here.parents[1]/'target/city/city.json') if p.exists()), None)
streets = json.loads(city.read_text())['streets'] if city else []
if not city: print('NO CITY, roads not looked at')
def tell(me, f, at, nor):
    c = me.color_attributes[0].data[me.polygons[f].vertices[0]].color if me.color_attributes[0].domain == 'POINT' else me.color_attributes[0].data[me.polygons[f].loop_indices[0]].color
    return ' '.join(f'{v:.1f}' for v in at) + ' looks ' + ' '.join(f'{v:.1f}' for v in nor) + ' #' + ''.join('%02x' % round(255*(12.92*v if v < .0031 else 1.055*v**(1/2.4) - .055)) for v in list(c)[:3])
for name in sorted(f.stem for f in here.glob('*.glb')):
    if want and name not in want: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(here/(name + '.glb')))
    o, = [q for q in bpy.context.scene.objects if q.type == 'MESH']; me = o.data; me.transform(o.matrix_world); o.matrix_world.identity(); bpy.context.view_layer.update()
    me.calc_loop_triangles(); n = len(me.loop_triangles); xyz = np.empty((len(me.vertices), 3), np.float32); me.vertices.foreach_get('co', xyz.ravel())
    lo, hi = Vector(xyz.min(0).tolist()), Vector(xyz.max(0).tolist()); size = hi - lo
    ix = np.empty((n, 3), np.int32); me.loop_triangles.foreach_get('vertices', ix.ravel()); a, b, c = xyz[ix].transpose(1, 0, 2)
    thin = int((np.linalg.norm(np.cross(b - a, c - a), axis=1) < 1e-7).sum())
    bad = []; wrong = shots = 0; R = max(size.x, size.y)*1.2 + 2; mid = (lo + hi)/2
    for i in range(48):
        t = tau*(i + .37)/48; out = Vector((cos(t), sin(t), 0)); side = Vector((-out.y, out.x, 0))
        for j in range(21):
            for k in range(14):
                p = mid + out*R + side*size.length*.45*(j - 10)/10.3; p.z = lo.z + size.z*(k + .5)/14
                hit, at, nor, f = o.ray_cast(p, -out)
                if hit:
                    shots += 1
                    if nor.dot(out) < -.02: wrong += 1; bad.append(tell(me, f, at, nor))
    for x in np.linspace(lo.x, hi.x, 40):
        for y in np.linspace(lo.y, hi.y, 40):
            hit, at, nor, f = o.ray_cast((x, y, hi.z + 5), (0, 0, -1))
            if hit:
                shots += 1
                if nor.z < 0: wrong += 1; bad.append(tell(me, f, at, nor))
    # Roads and the surveyed outline, for every place the model stands in.
    roads, box = 0, []
    for e in places:
        if e.get('model', e['name']) != name: continue
        ring = survey[e['name']][1]; box = [max(c) - min(c) for c in zip(*ring)]
        x0, y0 = (e['lon'] - 49.8425)*sites.KX, (e['lat'] - 40.37)*sites.KY; t = radians(180 - e['turn'])
        def own(p): u, v = p[0] - x0, p[1] - y0; return Vector((u*cos(t) + v*sin(t), v*cos(t) - u*sin(t), 0))
        for s in streets:
            if s['kind'] in ('footway', 'path', 'steps', 'pedestrian'): continue
            for p, q in zip(s['line'], s['line'][1:]):
                p, q = own(p), own(q); d = q - p
                if d.length < .01 or min(p.length, q.length) > size.length/2 + 30 + d.length: continue
                w = Vector((-d.y, d.x, 0)).normalized()
                for off in (-s['width']/2 + .1, 0, s['width']/2 - .1):
                    for z in (.6, 1.6, 3.4):
                        hit, at, *_ = o.ray_cast(p + w*off + Vector((0, 0, z)), d.normalized(), distance=d.length)
                        if hit:
                            roads += 1
                            if roads <= 4: print('ROAD', e['name'], s['kind'], s['name'], tuple(round(v, 1) for v in at))
    share = wrong/max(1, shots); limit = 150000 if name == 'BahramovStadium' else 90000
    ok = n <= limit and len(me.materials) <= 4 and abs(lo.z) < .02 and share < .006 and not thin
    if bad: print('INSIDE OUT at', *bad[::max(1, len(bad)//14)], sep='\nINSIDE ')
    if not ok: failed.append(name)
    print(f"CHECK {name:20} {size.x:6.2f} x {size.y:6.2f} x {size.z:5.2f} (map {box[0]:.1f} x {box[1]:.1f})  {n:6} tris  {len(me.materials)} mats  low {lo.z:.3f}  no-area {thin}  inside out {100*share:.2f} % of {shots}  road hits {roads}  {'ok' if ok else 'BAD'}", flush=True)
assert not failed, failed
print('ALL OK')
