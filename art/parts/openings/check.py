"""Read the binary again. No build state or sidecar dimensions are trusted."""
from pathlib import Path
import json,struct,re,sys
import numpy as np
from catalogue import catalogue
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'fronts'))
from mesh import unit
from check import coverage

raw=Path('Openings.glb').read_bytes()
magic,version,size,n,tag=struct.unpack_from('<4sIII4s',raw)
assert (magic,version,size,tag)==(b'glTF',2,len(raw),b'JSON')
doc=json.loads(raw[20:20+n])
assert struct.unpack_from('<I4s',raw,20+n)==(len(raw)-28-n,b'BIN\0')
def view(i):
    v=doc['bufferViews'][i]
    a=n+28+v['byteOffset']
    return raw[a:a+v['byteLength']]
def data(i,dim):
    a=doc['accessors'][i]
    assert a['componentType']==(5123 if dim==1 else 5126)
    assert a['type']==('SCALAR' if dim==1 else 'VEC'+str(dim))
    return np.frombuffer(view(a['bufferView']),'<u2' if dim==1 else '<f4').reshape(a['count'],dim)

assert len(doc['images'])==len(doc['textures'])==3
for i,im in enumerate(doc['images']):
    picture=view(im['bufferView'])
    assert doc['textures'][i]['source']==i and im['mimeType']=='image/png'
    assert picture[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',picture,16)==(2048,2048)
materials=[m['name'] for m in doc['materials']]
assert set(materials)=={'TintWall','OpeningFinish','GlowPane'}
for m in doc['materials']:
    pbr=m['pbrMetallicRoughness']
    assert m.get('alphaMode','OPAQUE')=='OPAQUE' and not m.get('doubleSided')
    assert pbr['baseColorTexture']['index']==0 and m['normalTexture']['index']==1
    assert pbr['metallicRoughnessTexture']['index']==m['occlusionTexture']['index']==2
rows=json.loads(Path('parts.json').read_text())
assert len(rows)==len(doc['nodes'])==len(doc['meshes'])==len(set(r['part'] for r in rows))==82
assert doc['scenes'][0]['nodes']==list(range(82))
counts={}
table=['# Reloaded openings','','| Part | Hole width × height (m) | Depth (m) | Projection (m) | Triangles | Materials |',
       '|---|---|---:|---:|---:|---:|']
panes={}
for index,(row,rule) in enumerate(zip(rows,catalogue(),strict=True)):
    key,w,h=row['part'],row['w'],row['h']
    assert row==dict(rule,deep=row['deep'],out=row['out']),key
    assert re.fullmatch('(?:Win[123]|[A-Z])[A-Za-z]+',key)
    assert doc['nodes'][index]==dict(name=key,mesh=index)
    m=doc['meshes'][index]
    assert m['name']==key and 1<=len(m['primitives'])<=4
    triangles=[]
    slots=set()
    overlay=row['role'] in ('bars','blind')
    for prim in m['primitives']:
        mat=materials[prim['material']]
        assert mat not in slots and prim.get('mode',4)==4
        slots.add(mat)
        p,norm,uv,col=[data(prim['attributes'][a],d) for a,d in
                       [('POSITION',3),('NORMAL',3),('TEXCOORD_0',2),('COLOR_0',3)]]
        idx=data(prim['indices'],1).reshape(-1,3)
        assert np.array_equal(np.unique(idx),np.arange(len(p))),key
        assert all(len(a)==len(p) and np.isfinite(a).all() for a in (p,norm,uv,col))
        assert 0<=uv.min()<=uv.max()<=1 and 0<=col.min()<=col.max()<=1,key
        v=p[idx]
        geom=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        assert np.min(np.linalg.norm(geom,axis=1))>1e-9,key
        assert np.min((unit(geom)[:,None,:]*norm[idx]).sum(2))>.998,key
        if mat=='TintWall':
            # Each reveal points towards a point in the opening. Arch infill faces the road.
            to_inside=np.array([0,h*.32,1])-v.mean(1)
            assert ((geom*to_inside).sum(1)>0).all(),key
            assert abs(p[:,2].max())<1e-5 and np.min(col)>.95,key
            if row['top']!='flat':assert (geom[:,2]>0).any()
        if mat=='GlowPane':
            assert (geom[:,2]>0).all() and np.max(abs(p[:,2]+.23))<1e-5,key
            panes[key]=uv.mean(0)
        back=np.max(v[:,:,2],axis=1)<-.22999
        assert (geom[back,2]>0).all(),key
        triangles.append(v)
    assert ('TintWall' in slots)==(not overlay)
    assert ('GlowPane' in slots)==(row['role']=='window' or key=='DoorBrownRound' or row['of'] in ('shop','shopdoor','doorglass'))
    v=np.concatenate(triangles)
    p=v.reshape(-1,3)
    assert np.allclose(p.min(0),[-w/2,0,-row['deep']],atol=.00001),(key,p.min(0))
    assert np.allclose(p.max(0),[w/2,h,row['out']],atol=.00001),(key,p.max(0))
    if not overlay:
        assert .18<=row['deep']<=.25
        coverage(v,w,h,key)
    if row['of']=='wide':
        ends=[p[np.isclose(p[:,0],x),1:] for x in [-w/2,w/2]]
        assert np.array_equal(*[np.unique(e,axis=0) for e in ends]),key
    door=row['role']=='door' or row['of'] in ('shopdoor','shut')
    assert (400<=len(v)<=1500 if door else 200<=len(v)<=900),(key,len(v))
    counts[key]=len(v)
    table.append(f"| {key} | {w:g} × {h:g} | {row['deep']:g} | {row['out']:g} | {len(v)} | {len(slots)} |")
for key,uv in panes.items():
    if key.endswith('B'):assert np.linalg.norm(uv-panes[key[:-1]+'A'])>.05,key
    if key.endswith('C'):assert all(np.linalg.norm(uv-panes[key[:-1]+s])>.05 for s in 'AB'),key
Path('views/Measurements.md').write_text('\n'.join(table)+'\n')
print('CHECK OK',len(rows),'parts,',sum(counts.values()),'triangles,',min(counts.values()),'to',max(counts.values()),
      'per part,',len(panes),'glazed, 76 closed holes, 4 strip end pairs, 3 shared 2048 maps')
