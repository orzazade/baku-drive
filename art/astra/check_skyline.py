"""Reopen exports and probe road clearances against citygen's projected streets."""
from pathlib import Path
import sys, bpy, math, json, struct
from mathutils import Vector
import numpy as np

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from catalogue import models,outer
data=root/'target'
city=None
if '--city' in sys.argv:
    city=json.loads(Path(sys.argv[sys.argv.index('--city')+1]).read_text())
    placed={k['name']:k for k in city['landmarks']}
    assert set(models)-outer <= placed.keys()
    assert not outer & placed.keys()

def lanes(name,obj):
    # Normal roads and access lanes, including those on sloping ground.
    x,y,z=placed[name]['at']
    a=math.radians(placed[name]['turn'])
    assert abs(math.remainder(placed[name]['turn']+models[name][1],360))<.001
    def local(p):
        u,v=p[0]-x,p[1]-y
        return Vector((u*math.cos(a)-v*math.sin(a),u*math.sin(a)+v*math.cos(a),p[2]-z))
    checked=0
    contacts=[]
    for road in city['streets']:
        line=road['line']
        for p,q in zip(line,line[1:]):
            if min(math.hypot(p[0]-x,p[1]-y),math.hypot(q[0]-x,q[1]-y))>140:continue
            start,end=local(p),local(q)
            step=end-start
            if step.length<.001:continue
            sideways=Vector((-step.y,step.x,0)).normalized()
            for offset in [0,-.93,.93]:
                for height in [.37,1.45]:
                    origin=start+sideways*offset+Vector((0,0,height))
                    hit,pos,*rest=obj.ray_cast(origin,step.normalized(),distance=step.length)
                    checked+=1
                    if hit:contacts.append((road['name'] or road['kind'],offset,tuple(round(v,2) for v in pos)))
    if contacts:print('CONTACT',name,len(contacts),contacts[::max(1,len(contacts)//6)][:6])
    return checked,len(contacts)

tests=hits=0
for name in models:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=root/(name+'.glb')
    with path.open('rb') as f:
        f.seek(12)
        n,kind=struct.unpack('<I4s',f.read(8))
        doc=json.loads(f.read(n))
    assert name.isalpha() and all(mat['name'].isalpha() for mat in doc['materials'])
    assert len(doc['nodes'])==len(doc['meshes'])==1
    assert not {'matrix','rotation','translation','scale'} & doc['nodes'][0].keys()
    assert doc['nodes'][0]['name']==name and len(doc['materials'])<=3
    assert all(g.get('alphaMode','OPAQUE')=='OPAQUE' for g in doc['materials'])
    assert len(doc['images'])==1 and 'bufferView' in doc['images'][0]
    bpy.ops.import_scene.gltf(filepath=str(path))
    obj,=bpy.context.selected_objects
    mesh=obj.data
    assert tuple(bpy.data.images[doc['images'][0]['name']].size)==(1024,1024)
    assert obj.location.length<.0001 and len(mesh.uv_layers)==1
    assert 0<len(mesh.loop_triangles)<1_000_000
    areas=np.empty(len(mesh.polygons),dtype=np.float32)
    mesh.polygons.foreach_get('area',areas)
    if not np.all(areas>0):print('DEGENERATE',name,sum(areas<=0))
    assert np.all(areas>0)
    indices=np.empty(len(mesh.loops),dtype=np.int32)
    mesh.loops.foreach_get('vertex_index',indices)
    assert np.all(np.bincount(indices,minlength=len(mesh.vertices))>0)
    assert mesh.name==name and obj.name==name
    assert max(p[2] for p in obj.bound_box)>8 and min(p[2] for p in obj.bound_box)<=0
    assert tuple(obj.scale)==(1,1,1)
    print('CHECK',name,len(mesh.loop_triangles),len(mesh.materials),tuple(round(a,2) for a in obj.dimensions),flush=True)
    if city and name not in outer:
        n,bad=lanes(name,obj)
        tests+=n
        hits+=bad
print('Checked',len(models),'exports and',tests,'road rays,',hits,'contacts')
assert not hits
