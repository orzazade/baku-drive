"""Metres in final glTF space. X right, Y up, Z towards the road. One primitive per part."""
import json,struct,math
from pathlib import Path
import numpy as np
from atlas import rect

def srgb(code):
    a=np.array(list(bytes.fromhex(code)))/255
    return np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)

def finish(tile,code):
    return tile,tuple(srgb(code))

def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)

def make_part():
    global verts,uv,indices,colors
    verts,uv,indices,colors=[],[],[],[]

def face(k,points,tex=None):
    tile,c=k if isinstance(k,tuple) else (k,(1,1,1))
    x,y,w,h=rect[tile]
    n=len(points)
    if tex is None:
        if tile in ('metal','wood','stone'):
            s=min(1,math.dist(points[0],points[1])*205/w)
            t=min(1,math.dist(points[0],points[-1])*205/h)
            a=(len(verts)*.13%1)*(1-s)
            b=(len(verts)*.37%1)*(1-t)
            tex=[(a,b),(a+s,b),(a+s,b+t),(a,b+t)]
        else:
            tex=[(0,0),(1,0),(1,1),(0,1)]
    base=len(verts)
    verts.extend(points)
    colors.extend([c]*n)
    uv.extend([((x+.5+u*(w-1))/2048,(y+.5+(1-v)*(h-1))/2048) for u,v in tex[:n]])
    for j in range(1,n-1):
        indices.append((base,base+j,base+j+1))

def panel(k,x,y,z,w,h,tex=None):
    face(k,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y+h,z),(x-w/2,y+h,z)],tex)

def box(k,x,y,z,w,h,d,omit=''):
    """Bottom Y, front Z. Omit b for attached backs, t/u for abutting top/underside."""
    assert min(w,h,d)>0,(x,y,z,w,h,d)
    l,r=x-w/2,x+w/2
    a,b=y,y+h
    q=z-d
    if 'f' not in omit: panel(k,x,y,z,w,h)
    if 'b' not in omit: face(k,[(r,a,q),(l,a,q),(l,b,q),(r,b,q)])
    if 'l' not in omit: face(k,[(l,a,q),(l,a,z),(l,b,z),(l,b,q)])
    if 'r' not in omit: face(k,[(r,a,z),(r,a,q),(r,b,q),(r,b,z)])
    if 't' not in omit: face(k,[(l,b,z),(r,b,z),(r,b,q),(l,b,q)])
    if 'u' not in omit: face(k,[(l,a,q),(r,a,q),(r,a,z),(l,a,z)])

def line(k,p,q,r,n=5):
    p,q=np.array(p),np.array(q)
    v=unit(q-p)
    a=unit(np.cross(v,[0,0,1] if abs(v[2])<.9 else [0,1,0]))*r
    b=np.cross(v,a)
    rim=[a*math.cos(i*math.tau/n)+b*math.sin(i*math.tau/n) for i in range(n)]
    for i,t in enumerate(rim):
        s=rim[i-1]
        face(k,[p+s,p+t,q+t,q+s])

def path(k,points,r,n=5):
    for p,q in zip(points,points[1:]):
        line(k,p,q,r,n)

def data():
    points=np.array(verts,'<f4')
    idx=np.array(indices,'<u2')
    tris=points[idx]
    n=unit(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]))
    normals=np.zeros_like(points)
    for col in idx.T:
        np.add.at(normals,col,n)
    return points,unit(normals),np.array(uv,'<f4'),np.array(colors,'<f4'),idx

def save(name,parts,pics):
    buf=bytearray()
    views,accessors,meshes,nodes=[],[],[],[]
    def put(raw):
        views.append(dict(buffer=0,byteLength=len(raw),byteOffset=len(buf)))
        buf.extend(raw)
        buf.extend(bytes(-len(buf)%4))
        return len(views)-1
    def accessor(a,kind):
        item=dict(bufferView=put(a.tobytes()),componentType=5123 if kind=='SCALAR' else 5126,
                  type=kind,count=a.size if kind=='SCALAR' else len(a))
        if kind=='VEC3':
            item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accessors.append(item)
        return len(accessors)-1
    for key,(p,n,t,c,i) in parts.items():
        attr=dict(POSITION=accessor(p,'VEC3'),NORMAL=accessor(n,'VEC3'),
                  TEXCOORD_0=accessor(t,'VEC2'),COLOR_0=accessor(c,'VEC3'))
        prim=dict(attributes=attr,indices=accessor(i,'SCALAR'),material=0)
        nodes.append(dict(mesh=len(meshes),name=key))
        meshes.append(dict(name=key,primitives=[prim]))
    images=[dict(name=name+suffix,mimeType='image/png',bufferView=put(raw))
            for suffix,raw in zip(('Color','Normal','Shade'),pics)]
    mat=dict(name=name+'Finish',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),
             metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2))
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],
             nodes=nodes,meshes=meshes,materials=[mat],images=images,textures=[dict(source=j) for j in range(3)],
             buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=accessors)
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    Path(name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')
                                  +header+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def load(name):
    raw=Path(name+'.glb').read_bytes()
    magic,version,total,size,tag=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,total,tag)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+size])
    def block(i):
        view=doc['bufferViews'][i]
        start=size+28+view['byteOffset']
        return raw[start:start+view['byteLength']]
    def read(i):
        a=doc['accessors'][i]
        return np.frombuffer(block(a['bufferView']),{5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    parts={}
    assert len(doc['nodes'])==len(doc['meshes'])==len(doc['scenes'][0]['nodes'])
    for j,node in enumerate(doc['nodes']):
        m=doc['meshes'][j]
        assert node==dict(name=m['name'],mesh=j)
        prim,=m['primitives']
        assert prim['material']==0
        parts[m['name']]=tuple(read(prim['attributes'][a]) for a in ('POSITION','NORMAL','TEXCOORD_0','COLOR_0'))+(read(prim['indices']).reshape(-1,3),)
    return doc,parts,[block(im['bufferView']) for im in doc['images']]
