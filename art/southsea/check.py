"""Reads every GLB back: blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py [-- names]
Size, triangles, materials, a closed foot 3 m under the ground, no faces without area, faces that look outward from all sides,
the surveyed outline filled, and no centre line of a road of the map inside the walls lower than 3.5 m."""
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
streets = sites.roads(); print(len(streets), 'roads of the map')
def tell(me, f, at, nor):
    a = me.color_attributes[0]; c = a.data[me.polygons[f].vertices[0] if a.domain == 'POINT' else me.polygons[f].loop_indices[0]].color
    return ' '.join(f'{v:.1f}' for v in at) + ' looks ' + ' '.join(f'{v:.1f}' for v in nor) + ' #' + ''.join('%02x' % round(255*(12.92*v if v < .0031 else 1.055*v**(1/2.4) - .055)) for v in list(c)[:3])
def inside(x, y, r):
    c = False
    for (a, b), (d, e) in zip(r, r[1:] + r[:1]):
        if (b > y) != (e > y) and x < (d - a)*(y - b)/(e - b) + a: c = not c
    return c
def away(x, y, r):
    """How far a point lies outside the outline."""
    if inside(x, y, r): return 0.
    p = Vector((x, y)); best = 1e9
    for a, b in zip(r, r[1:] + r[:1]):
        a, b = Vector(a), Vector(b); d = b - a; best = min(best, (p - a - d*max(0, min(1, (p - a).dot(d)/max(1e-9, d.length_squared)))).length)
    return best
# A road that really goes up into the place: the map maker has to end it at the outline. name -> its way
ENDS = {'FlagPole': 249204942}
for e in places:
    name = e['name']
    file = e.get('model', name)
    if want and name not in want and file not in want: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(here/(file + '.glb')))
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
            hit, at, nor, f = o.ray_cast((x, y, lo.z - 5), (0, 0, 1))            # from below: the foot is closed
            if hit:
                shots += 1
                if nor.z > 0: wrong += 1; bad.append(tell(me, f, at, nor))
    ring = survey[name][1]; box = [max(c) - min(c) for c in zip(*ring)]; full = seen = 0; holes = []
    for x in np.linspace(min(p[0] for p in ring), max(p[0] for p in ring), 60):
        for y in np.linspace(min(p[1] for p in ring), max(p[1] for p in ring), 60):
            if not inside(x, y, ring): continue
            seen += 1; hit, at, *_ = o.ray_cast((x, y, hi.z + 5), (0, 0, -1)); full += bool(hit)
            if not hit: holes.append((round(float(x), 1), round(float(y), 1)))
    over = max(away(x, y, ring) for x, y, z in xyz[xyz[:, 2] < 3.][::max(1, len(xyz)//4000)].tolist())
    x0, y0 = (e['lon'] - 49.8425)*sites.KX, (e['lat'] - 40.37)*sites.KY; t = radians(180 - e['turn']); roads = centre = 0
    def own(p): u, v = p[0] - x0, p[1] - y0; return Vector((u*cos(t) + v*sin(t), v*cos(t) - u*sin(t), 0))
    for s in streets:
        if s['kind'] in ('footway', 'path', 'steps', 'pedestrian'): continue
        if s['id'] == ENDS.get(name): print('ENDS', name, 'way', s['id'], 'left out of the check'); continue
        for p, q in zip(s['line'], s['line'][1:]):
            p, q = own(p), own(q); d = q - p
            if d.length < .01 or min(p.length, q.length) > size.length/2 + 30 + d.length: continue
            w = Vector((-d.y, d.x, 0)).normalized()
            for off in (-s['width']/2 + .1, 0, s['width']/2 - .1):
                for z in (.6, 1.6, 3.4):
                    hit, at, *_ = o.ray_cast(p + w*off + Vector((0, 0, z)), d.normalized(), distance=d.length)
                    if hit:
                        roads += 1; centre += off == 0
                        if roads <= 4: print('ROAD', name, s['kind'], s['name'], 'middle' if off == 0 else 'edge', tuple(round(v, 1) for v in at))
    share = wrong/max(1, shots)
    ok = n <= 90000 and len(me.materials) <= 4 and abs(lo.z + 3) < .02 and share < .006 and not thin and not centre and full/seen > .97
    if bad: print('INSIDE OUT at', *bad[::max(1, len(bad)//10)], sep='\nINSIDE ')
    if full/seen <= .995: print('EMPTY', name, holes[::max(1, len(holes)//8)])
    if not ok: failed.append(name)
    print(f"CHECK {name:16} {size.x:6.2f} x {size.y:6.2f} x {hi.z:6.2f} high (map {box[0]:.1f} x {box[1]:.1f})  {n:6} tris  {len(me.materials)} mats  foot {lo.z:.2f}  no-area {thin}  inside out {100*share:.2f} % of {shots}  outline filled {100*full/seen:.1f} %, over it by {over:.1f} m  roads: middle {centre}, all {roads}  {'ok' if ok else 'BAD'}", flush=True)
assert not failed, failed
print('ALL OK')
