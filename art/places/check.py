"""Import each GLB in isolation. Check payloads against the private placements and shared city streets."""
import bpy,json,sys,struct,math
from pathlib import Path
from mathutils import Vector
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sites import root,survey,kx,ky

# Envelope of the model including its architecture and exterior steps, metres.
sizes={
    'StationHall': (134.28,53.12,34.81), 'TazaPirMosque': (28.57,30.76,32.99), 'GuliyevHouse': (16.12,23.93,13.51),
    'JumaMosque': (22.65,22.48,21.57), 'SabunchuStation': (47.56,16.31,21.93),
    'ShirvanshahPalace': (78.95,78.78,23.48), 'MuhammadMosque': (12.44,8.82,18.9),
    'OperaTheatre': (34.63,57.66,22.67), 'DramaTheatre': (40.05,76.33,25.35),
    'Philharmonic': (63.6,97.47,26.54), 'NizamiMuseum': (46.67,47.29,20.44),
    'Ismailiyya': (43,58.4,26.5), 'CityHall': (79,68.7,38.1),
}
trial=json.loads((root/'target/city/city.json').read_text())
placed={e['name']:e for e in trial['landmarks']}
city=json.loads((root.parents[1]/'target/city/city.json').read_text())
data=survey()
items=json.loads((root/'places.json').read_text())
assert items==[v[0] for k,v in data.items() if (root/(k+'.glb')).exists()]
assert items and {e['name'] for e in items}==set(sizes)
def roads(obj,item):
    name=item['name']
    place=placed[name]
    x,y,z=place['at']
    assert abs((item['lat']-40.37)*ky-y)<.01 and abs((item['lon']-49.8425)*kx-x)<.01
    a=math.radians(place['turn'])
    assert abs(math.remainder(place['turn']-item['turn']+180,360))<.001
    def local(p):
        u,v=p[0]-x,p[1]-y
        return Vector((u*math.cos(a)-v*math.sin(a),u*math.sin(a)+v*math.cos(a),p[2]-z))
    checked=0
    hits=[]
    for road in city['streets']:
        for p,q in zip(road['line'],road['line'][1:]):
            if min(math.hypot(p[0]-x,p[1]-y),math.hypot(q[0]-x,q[1]-y))>140:continue
            start,end=local(p),local(q)
            step=end-start
            if step.length<.001:continue
            sideways=Vector((-step.y,step.x,0)).normalized()
            # Include both lane edges, plus a horizontal projection to catch steep downhill roads.
            half=road['width']/2-.08
            for offset in [0,-.93,.93,-half,half]:
                for height in [.37,1.45,2.55,None]:
                    origin=start+sideways*offset
                    delta=step.copy()
                    if height is None:origin.z,delta.z=.55,0
                    else:origin.z+=height
                    hit,pos,*_=obj.ray_cast(origin,delta.normalized(),distance=delta.length)
                    checked+=1
                    if hit:hits.append((road['name'] or road['kind'],offset,tuple(round(v,2) for v in pos)))
    if hits:print('CONTACT',name,len(hits),hits[::max(1,len(hits)//8)][:8])
    return checked,len(hits)

rays=contacts=0
textures={}
for item in items:
    name=item['name']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=root/(name+'.glb')
    raw=path.read_bytes()
    magic,version,length,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,length,kind)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+n])
    assert name.isalpha() and doc['nodes']==[dict(mesh=0,name=name)]
    single,=doc['meshes']
    assert single['name']==name
    assert 1<=len(doc['materials'])<=4 and 1<=len(doc['images'])<=6
    for mat in doc['materials']:
        assert mat['name'].isalpha() and mat.get('alphaMode','OPAQUE')=='OPAQUE'
    for part in single['primitives']:
        assert {'NORMAL','POSITION','TEXCOORD_0','COLOR_0'}<=part['attributes'].keys()
    bpy.ops.import_scene.gltf(filepath=str(path))
    obj,=bpy.context.selected_objects
    mesh=obj.data
    for image in doc['images']:
        assert tuple(bpy.data.images[image['name']].size)==(1024,1024)
        view=doc['bufferViews'][image['bufferView']]
        start=28+n+view['byteOffset']
        blob=raw[start:start+view['byteLength']]
        assert textures.setdefault(image['name'],blob)==blob
    assert mesh.name==obj.name==name and len(mesh.uv_layers)==1
    assert obj.location.length<.0001 and tuple(obj.scale)==(1,1,1)
    assert 0<len(mesh.loop_triangles)<60000
    assert max(abs(a-b) for a,b in zip(sizes[name],obj.dimensions))<.16,(name,obj.dimensions[:])
    assert abs(min(p[2] for p in obj.bound_box))<.001
    xyz=np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',xyz.ravel())
    assert np.isfinite(xyz).all()
    # Ground vertices tie both origin and yaw to the original survey, even for concave courts.
    foot=xyz[abs(xyz[:,2])<.001,:2]
    outer,holes=data[name][1:]
    for ring in outer+holes:
        for j,point in enumerate(ring):
            tolerance=1.41 if name=='CityHall' and j==0 else .004
            assert np.min(np.linalg.norm(foot-point,axis=1))<tolerance,(name,point)
    if not outer:
        assert np.linalg.norm((foot.min(0)+foot.max(0))*.5)<.6
    ix=np.empty((len(mesh.polygons),3),np.int32)
    mesh.loops.foreach_get('vertex_index',ix.ravel())
    assert np.all(np.bincount(ix.ravel(),minlength=len(xyz))>0)
    a,b,c=xyz[ix].transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    length=np.linalg.norm(normals,axis=1)
    assert (length>1e-9).all(),(name,'degenerate',sum(length<=1e-9))
    # Geometric winding must agree with the GLB shading normals at all three corners.
    shading=np.empty((len(mesh.loops),3),np.float32)
    mesh.corner_normals.foreach_get('vector',shading.ravel())
    dots=np.einsum('ij,ikj->ik',normals/length[:,None],shading.reshape(-1,3,3))
    assert dots.min()>.98,(name,dots.min())
    assert not np.any((a[:,2]==0)&(b[:,2]==0)&(c[:,2]==0)&(normals[:,2]<0))
    # A roof seen from above and street faces approached from all four compass points face out.
    for axis in [(0,0,1),(0,1,0),(0,-1,0),(1,0,0),(-1,0,0)]:
        direction=Vector(axis)
        samples=0
        for f in np.linspace(-.43,.43,17):
            side=Vector((axis[1],-axis[0],0)) if axis[2]==0 else Vector((1,0,0))
            start=direction*200+side*f*max(obj.dimensions[:2])+Vector((0,0,2.1))
            hit,pt,normal,_=obj.ray_cast(start,-direction)
            if hit:
                samples+=1
                assert normal.dot(direction)>0,(name,axis,pt[:],normal[:])
        assert samples,(name,axis)
    tests,bad=roads(obj,item)
    rays+=tests
    contacts+=bad
    print('CHECK',name,len(mesh.loop_triangles),len(mesh.materials),tuple(round(a,2) for a in obj.dimensions),tests,'rays',flush=True)
print('Checked',len(items),'exports,',len(textures),'shared images,',rays,'road rays,',contacts,'contacts',flush=True)
assert rays and not contacts and len(textures)<=6
