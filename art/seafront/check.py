"""Check the shipped binary, including the normals and colours actually sent to Unreal."""
from pathlib import Path
import bpy, json, struct, sys
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from sizes import bounds,shore

def glb(path):
    with path.open('rb') as f:
        magic,version,length,n,kind=struct.unpack('<4sII I4s',f.read(20))
        assert magic==b'glTF' and version==2 and length==path.stat().st_size and kind==b'JSON'
        doc=json.loads(f.read(n))
        n,kind=struct.unpack('<I4s',f.read(8))
        assert kind==b'BIN\0'
        blob=f.read(n)
    assert len(doc['images'])==1
    view=doc['bufferViews'][doc['images'][0]['bufferView']]
    start=view.get('byteOffset',0)
    img=blob[start:start+view['byteLength']]
    assert img[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',img[16:24])==(1024,1024)
    assert all(mat['name'].isalpha() and mat.get('alphaMode','OPAQUE')=='OPAQUE' for mat in doc['materials'])
    for node in doc['nodes']:
        assert not set(node)&{'matrix','translation','rotation','scale','children'}
        mesh=doc['meshes'][node['mesh']]
        assert node['name'].isalpha() and node['name']==mesh['name']
        for part in mesh['primitives']:
            assert {'POSITION','NORMAL','TEXCOORD_0','COLOR_0'}<=part['attributes'].keys()
            assert part.get('mode',4)==4
    return doc,img

def inspect(o):
    name=o.name
    mesh=o.data
    assert mesh.name==name and o.location.length<1e-6 and tuple(o.scale)==(1,1,1)
    assert 1<=len(mesh.materials)<=4 and len(mesh.uv_layers)==1
    box=np.array(o.bound_box)
    ends=np.array([box.min(0),box.max(0)])
    assert np.max(abs(ends-np.array(bounds[name])))<.0151,(name,ends)
    assert 0<len(mesh.loop_triangles)<(3000 if name in shore-{'Barge'} else 60000)
    n=len(mesh.vertices)
    p=np.empty(n*3,np.float32)
    mesh.vertices.foreach_get('co',p)
    p=p.reshape(-1,3).astype(float)
    index=np.empty(len(mesh.loops),np.int32)
    mesh.loops.foreach_get('vertex_index',index)
    assert (np.bincount(index,minlength=n)>0).all()
    a,b,c=p[index].reshape(-1,3,3).transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    area=np.linalg.norm(normal,axis=1)
    assert min(area)>1e-10,(name,'degenerate',sum(area<=1e-10))
    # Reject flipped triangles, including triangulated n-gons, relative to authored normals.
    custom=np.empty(index.size*3,np.float32)
    mesh.corner_normals.foreach_get('vector',custom)
    dot=np.einsum('ij,ikj->ik',normal/area[:,None],custom.reshape(-1,3,3))
    assert (dot>0).all(),(name,'reversed',sum(dot.min(1)<=0),a[dot.min(1)<=0][:3])
    volume=np.einsum('ij,ij->',normal,a)/6
    if name=='SeaWall':
        # An open revetment has no signed volume. Its dressed stone must face the bay.
        front=(a[:,2]<-.20)&(abs(normal[:,1])>.85*area)
        assert (-normal[front,1]).sum()>26 and (normal[front,1]<0).all()
    else:assert volume>0,(name,volume)
    print('CHECK',name,len(area),len(mesh.materials),tuple(round(float(t),3) for t in o.dimensions))
    return len(area)

from road import lanes,expected as placements
assert placements.keys()==bounds.keys()-shore
assert len(placements)==len(json.loads((root/'seafront.json').read_text()))
rows=['# Seafront measurements','',
      'Blender reimport, metres in local X, Y and Z. Height includes any part below the origin. Road rays cover fixed placements only.','',
      '| File | Mesh | Width × depth × height | Triangles | Slots | Road rays |',
      '|---|---|---|---:|---:|---:|']
tests=hits=total=0
texture=None
for file in ['Shore']+sorted(bounds.keys()-shore):
    path=root/(file+'.glb')
    doc,img=glb(path)
    assert texture is None or img==texture
    texture=img
    expected=shore if file=='Shore' else {file}
    assert len(doc['meshes'])==len(doc['nodes'])==len(expected)
    assert {node['name'] for node in doc['nodes']}==expected
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objects=list(bpy.context.selected_objects)
    assert {o.name for o in objects}==expected
    for o in sorted(objects,key=lambda o:o.name):
        count=inspect(o)
        total+=count
        n='—'
        if o.name not in shore:
            n,bad=lanes(o)
            tests+=n
            hits+=bad
            assert n>0,o.name
        dims=' × '.join(f'{d:.3f}' for d in o.dimensions)
        rows.append(f'| [{path.name}]({path.name}) | {o.name} | {dims} | {count:,} | {len(o.data.materials)} | {n} |')
print('Road rays',tests,'contacts',hits)
assert tests>0 and hits==0
rows+=['',f'{len(bounds)} meshes, {total:,} triangles. {tests:,} road rays, {hits} contacts.']
(root/'measurements.md').write_text('\n'.join(rows)+'\n')
print('PASS',len(bounds),'meshes,',total,'triangles, one shared 1024 square texture')
