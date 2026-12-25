"""Reads every GLB back: blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py [-- names]
Size, triangles, materials, a foot 3 m under z = 0, no faces without area, faces that look outward from all sides, how much of the map's outline
the model covers and how far it goes over it, and no road of the city inside the walls lower than 3.5 m."""
import bpy, json, sys
from math import cos, sin, tau, radians
from pathlib import Path
from mathutils import Vector
import numpy as np
here = Path(__file__).resolve().parent; sys.path.insert(0, str(here))
import sites
LOOSE = {}                                            # name: lower limit for the outline, with the reason
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
survey = sites.survey(); failed, done = [], 0
if not want:
    places = json.loads((here/'places.json').read_text())
    assert places == [r for r, _ in survey.values() if (here/sites.file(r)).exists()], 'places.json is old'
    ids = [i for e in places for i in e['replaces']]; assert len(set(ids)) == len(ids) and all(e['replaces'] for e in places)
city = next((p for p in (here.parents[1]/'target/city-try/city.json', here.parents[1]/'target/city/city.json') if p.exists()), None)
streets = json.loads(city.read_text())['streets'] if city else []
edge = max((p[0] for s in streets for p in s['line']), default=-1e9)
def lines():
    """Streets east of the finished city, from the map itself, with a usual width for their kind."""
    import gzip
    wide = dict(motorway=15, trunk=15, primary=13, secondary=10, tertiary=8, residential=6, unclassified=6, service=4); nodes, ways = {}, {}
    for f in (*sorted((here.parents[1]/'mapdata/source').glob('osm-*.json.gz')), here.parents[1]/'target/eastmap/osm-more-east-2026-12-24.json.gz'):
        if f.exists():
            for e in json.load(gzip.open(f))['elements']:
                if e['type'] == 'node': nodes[e['id']] = ((e['lon'] - 49.8425)*sites.KX, (e['lat'] - 40.37)*sites.KY)
                elif e['type'] == 'way' and e.get('tags', {}).get('highway', '').replace('_link', '') in wide: ways[e['id']] = e
    for i, e in ways.items():
        t = e['tags']; p = [nodes[n] for n in e['nodes'] if n in nodes]
        if t.get('tunnel') in ('yes', 'building_passage') or t.get('bridge') == 'yes' or not p or max(q[0] for q in p) < edge: continue
        k = t['highway']; yield dict(kind=k, name=t.get('name', str(i)), width=5 if '_link' in k else wide[k], line=p)
streets = [s for s in streets] + list(lines())
def inside(p, r): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0])*(p[1] - a[1])/(b[1] - a[1]) + a[0] for a, b in zip(r, r[1:] + r[:1])) % 2
def tell(me, f, at, nor):
    a = me.color_attributes[0]; c = a.data[me.polygons[f].vertices[0] if a.domain == 'POINT' else me.polygons[f].loop_indices[0]].color
    return ' '.join(f'{v:.1f}' for v in at) + ' looks ' + ' '.join(f'{v:.1f}' for v in nor) + ' #' + ''.join('%02x' % round(255*(12.92*v if v < .0031 else 1.055*v**(1/2.4) - .055)) for v in list(c)[:3])
for name, file in sorted((r['name'], sites.file(r)) for r, _ in survey.values() if (here/sites.file(r)).exists()):
    if want and name not in want and file[:-4] not in want: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(here/file))
    o, = [q for q in bpy.context.scene.objects if q.type == 'MESH']; me = o.data; me.transform(o.matrix_world); o.matrix_world.identity(); bpy.context.view_layer.update()
    me.calc_loop_triangles(); n = len(me.loop_triangles); xyz = np.empty((len(me.vertices), 3), np.float32); me.vertices.foreach_get('co', xyz.ravel())
    lo, hi = Vector(xyz.min(0).tolist()), Vector(xyz.max(0).tolist()); size = hi - lo
    ix = np.empty((n, 3), np.int32); me.loop_triangles.foreach_get('vertices', ix.ravel()); a, b, c = xyz[ix].transpose(1, 0, 2)
    thin = int((np.linalg.norm(np.cross(b - a, c - a), axis=1) < 1e-7).sum())
    bad = []; wrong = shots = 0; R = max(size.x, size.y)*1.2 + 2; mid = (lo + hi)/2
    for i in range(48):
        t = tau*(i + .37)/48; out = Vector((cos(t), sin(t), 0)); side = Vector((-out.y, out.x, 0))
        for j in range(21):
            for k in range(18):
                p = mid + out*R + side*size.length*.45*(j - 10)/10.3; p.z = lo.z + size.z*(k + .5)/18
                hit, at, nor, f = o.ray_cast(p, -out)
                if hit:
                    shots += 1
                    if nor.dot(out) < -.02: wrong += 1; bad.append(tell(me, f, at, nor))
    row, ring = survey[name]; full = hits = 0; over = 0
    for x in np.linspace(lo.x + .02, hi.x - .02, 60):          # not along the very edge, where a ray only grazes
        for y in np.linspace(lo.y + .02, hi.y - .02, 60):
            hit, at, nor, f = o.ray_cast((x, y, hi.z + 5), (0, 0, -1)); q = inside((x, y), ring); full += q; hits += bool(q and hit); over += bool(hit and not q)
            if hit:
                shots += 1
                if nor.z < 0: wrong += 1; bad.append(tell(me, f, at, nor))
    roads = 0; x0, y0 = (row['lon'] - 49.8425)*sites.KX, (row['lat'] - 40.37)*sites.KY; t = radians(180 - row['turn'])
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
                        if roads <= 4: print('ROAD', name, s['kind'], s['name'], 'off centre %.1f' % off, tuple(round(v, 1) for v in at))
    done += 1; share = wrong/max(1, shots); box = [max(c) - min(c) for c in zip(*ring)]
    ok = n <= 90000 and len(me.materials) <= 4 and lo.z <= -2.98 and share < .006 and not thin and hits > LOOSE.get(name, .97)*full and not roads
    if bad: print('INSIDE OUT at', *bad[::max(1, len(bad)//10)], sep='\nINSIDE ')
    if not ok: failed.append(name)
    print(f"CHECK {name:20} {size.x:6.2f} x {size.y:6.2f} x {hi.z:5.2f} over ground (map {box[0]:.1f} x {box[1]:.1f})  {n:6} tris  {len(me.materials)} mats  low {lo.z:.2f}  no-area {thin}  inside out {100*share:.2f} % of {shots}  outline covered {100*hits/max(1, full):.1f} %, over it {100*over/max(1, full):.1f} %  road hits {roads}  {'ok' if ok else 'BAD'}", flush=True)
assert done, 'nothing was checked'
assert not failed, failed
print('ALL OK')
