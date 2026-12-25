"""X right, Y up, Z into the street. Geometry in final glTF space, in metres."""
from math import cos,sin,tau,pi
from pathlib import Path
import sys,json,struct
import numpy as np
sys.path.append(str(Path('../../fronts').resolve()))
import mesh
from surface import tiles,maps

def finish(name,code='ffffff',tile='metal'):
    return name,tile,tuple(mesh.srgb(code))

def fixed(code,tile='metal'): return finish('Enamel',code,tile)
def shade(m,k): return m[0],m[1],tuple(a*k for a in m[2])
stone=finish('TintStone',tile='stone')
iron=finish('TintMetal')
paint=finish('TintPaint',tile='wood')
cloth=finish('TintCloth',tile='cloth')
sign=finish('TintSign')
black=fixed('332f2c')
steel=fixed('a7a8a1')
brass=fixed('bc9350')
white=fixed('f3efe5')
parts={}
table=[]

def start():
    global faces
    faces=[]

def face(m,p,uv=None):
    # Project flat faces in world coordinates. Metre runs span one texture period.
    if uv is None:
        a,b,c=map(np.array,p[:3])
        axis=np.argmax(abs(np.cross(b-a,c-a)))
        i,j=[(2,1),(0,2),(0,1)][axis]
        uv=[(q[i],-q[j]) for q in p]
        lo,hi=np.min(uv,0),np.max(uv,0)
        size=np.maximum(1,hi-lo)
        uv=(np.array(uv)-lo)/size
    faces.append((m,p,uv))

def box(m,x,y,z,w,h,d,omit=''):
    """Centre x, bottom y, street face z."""
    l,r=x-w/2,x+w/2
    a,b=y,y+h
    q=z-d
    if 'f' not in omit: face(m,[(l,a,z),(r,a,z),(r,b,z),(l,b,z)])
    if 'b' not in omit and abs(q)>1e-8: face(m,[(r,a,q),(l,a,q),(l,b,q),(r,b,q)])
    if 'l' not in omit: face(m,[(l,a,q),(l,a,z),(l,b,z),(l,b,q)])
    if 'r' not in omit: face(m,[(r,a,z),(r,a,q),(r,b,q),(r,b,z)])
    if 't' not in omit: face(m,[(l,b,z),(r,b,z),(r,b,q),(l,b,q)])
    if 'u' not in omit: face(m,[(l,a,q),(r,a,q),(r,a,z),(l,a,z)])

def loft(m,rings,ends='ab'):
    for a,b in zip(rings,rings[1:]):
        for i in range(len(a)):
            face(m,[a[i-1],a[i],b[i],b[i-1]])
    if 'a' in ends: face(m,rings[0][::-1])
    if 'b' in ends: face(m,rings[-1])

def tube(m,path,r,n=6,ends='ab'):
    pts=np.array(path,float)
    v=mesh.unit(np.diff(pts,axis=0))
    tangents=np.vstack([v[0],mesh.unit(v[1:]+v[:-1]),v[-1]])
    a=np.eye(3)[np.argmin(abs(v[0]))]
    rings=[]
    for j,(p,t) in enumerate(zip(pts,tangents)):
        b=mesh.unit(np.cross(t,a))
        a=np.cross(b,t)
        radius=r if np.isscalar(r) else r[j]
        rings.append([p+radius*(a*cos(i*tau/n)+b*sin(i*tau/n)) for i in range(n)])
    for index in (0,-1):
        if pts[index,2]==0 and abs(tangents[index,2])>.75:
            for p in rings[index]: p[2]=0
            ends=ends.replace("a" if not index else "b","")
    loft(m,rings,ends)

def line(m,a,b,r,n=6,ends='ab'): tube(m,[a,b],r,n,ends)
def lathe(m,x,z,profile,n=12):
    tube(m,[(x,y,z) for y,r in profile],[r for y,r in profile],n)

def profile(m,x,w,outline,ends='ab'):
    # Counterclockwise in height/depth. Caps may be concave, so use strips separately.
    loft(m,[[(u,y,z) for y,z in outline] for u in (x-w/2,x+w/2)],ends)

def redirect(begin,transform):
    for i in range(begin,len(faces)):
        m,p,uv=faces[i]
        faces[i]=(m,[transform(*q) for q in p],uv)

def finish_part(name,kind,role='more',**extra):
    groups={}
    for (mat,tile,color),points,uv in faces:
        groups.setdefault(mat,[]).append((tile,color,points,uv))
    parts[name]={}
    for mat,polys in groups.items():
        mesh.make_part()
        for tile,color,points,uv in polys:
            x,y,w,h=tiles[tile]
            start=len(mesh.verts)
            mesh.verts.extend(points)
            mesh.colors.extend([color]*len(points))
            mesh.uv.extend([((x+8.5+u*(w-17))/1024,(y+8.5+v*(h-17))/1024) for u,v in uv])
            mesh.indices.extend((start,start+i,start+i+1) for i in range(1,len(points)-1))
        parts[name][mat]=mesh.data()
    p=np.vstack([a[0] for a in parts[name].values()])
    l,y,z=p.min(0)
    r,t,d=p.max(0)
    assert z>=-1e-6 and len(groups)<=4,(name,z,groups.keys())
    table.append(dict(part=name,of=kind,role=role,w=round(float(r-l),5),h=round(float(t-y),5),
                      deep=0,out=round(float(d),5),**extra))

def save():
    buf=bytearray()
    views,accessors,meshes,nodes,materials=[],[],[],[],[]
    names=sorted(set(k for group in parts.values() for k in group))
    def put(raw):
        views.append(dict(buffer=0,byteLength=len(raw),byteOffset=len(buf)))
        buf.extend(raw)
        buf.extend(bytes(-len(buf)%4))
        return len(views)-1
    def accessor(a,kind):
        item=dict(bufferView=put(a.tobytes()),componentType=5123 if kind=='SCALAR' else 5126,
                  type=kind,count=a.size if kind=='SCALAR' else len(a))
        if kind=='VEC3': item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accessors.append(item)
        return len(accessors)-1
    for key,group in parts.items():
        prims=[]
        for mat,(p,n,t,c,i) in group.items():
            attr=dict(POSITION=accessor(p,'VEC3'),NORMAL=accessor(n,'VEC3'),
                      TEXCOORD_0=accessor(t,'VEC2'),COLOR_0=accessor(c,'VEC3'))
            prims.append(dict(attributes=attr,indices=accessor(i,'SCALAR'),material=names.index(mat)))
        nodes.append(dict(mesh=len(meshes),name=key))
        meshes.append(dict(name=key,primitives=prims))
    images=[dict(name='Balcony'+suffix,mimeType='image/png',bufferView=put(raw))
            for suffix,raw in zip(('Color','Normal','Shade'),maps())]
    for name in names:
        m=dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),
               metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2))
        if name=='GlowLamp': m['emissiveFactor']=[1,.68,.36]
        materials.append(m)
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],
             nodes=nodes,meshes=meshes,materials=materials,images=images,textures=[dict(source=j) for j in range(3)],
             buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=accessors)
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    Path('Balconies.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')
                                      +header+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    Path('parts.json').write_text('[\n  '+',\n  '.join(json.dumps(row) for row in table)+'\n]\n')
    print('BUILD OK',len(parts),'parts')
