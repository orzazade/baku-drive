"""Geometry in glTF axes. X right, Y up, Z out. Independent flat facets on cut edges."""
import json, struct
from math import pi,tau,cos,sin,hypot,atan2,sqrt
from pathlib import Path
import numpy as np

def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)

verts,indices,colors,uv=[],[],[],[]
tiles=False

def face(*points,tone=1,tex=None):
    p=np.array(points)
    cross=np.cross(p[1]-p[0],p[2]-p[0])
    assert np.linalg.norm(cross)>1e-10,points
    axis=np.argmax(abs(cross))
    # Project onto the dominant plane. One repeat per running metre.
    u=p[:,2] if axis==0 else p[:,0]
    v=p[:,2] if axis==1 else p[:,1]
    if tex is None:
        if tiles=='horizontal':
            s,t=u+.5,.34-v*.32
        elif tiles=='vertical':
            s,t=(u+.5,.5-v*.45) if axis==1 else (v,.5-u*.45)
        else:
            s,t=u*.38+.5,.68-v*.28
        if cross[1]<0 and axis==1:
            t=.04+v*.09
        tex=list(zip(s,t))
    base=len(verts)
    verts.extend(p)
    uv.extend(tex)
    colors.extend([(tone,)*3]*len(p))
    for j in range(1,len(p)-1):
        indices.append((base,base+j,base+j+1))

def prism(poly,b,f,tone=1,back=False):
    """Convex counterclockwise face, front and exposed edges."""
    front=[(x,y,f) for x,y in poly]
    rear=[(x,y,b) for x,y in poly]
    face(*front,tone=tone)
    if back: face(*reversed(rear),tone=tone)
    for j,a in enumerate(front):
        face(front[j-1],rear[j-1],rear[j],a,tone=tone)

def box(x,y,w,h,b,f,tone=1,back=False):
    l,r=x-w/2,x+w/2
    prism([(l,y),(r,y),(r,y+h),(l,y+h)],b,f,tone,back)

def sweep(path,prof,cap=False,tone=1):
    """Stations (x, y, outward x, outward y). Profile goes from inner to outer."""
    rows=[[(x+dx*a,y+dy*a,z) for a,z in prof] for x,y,dx,dy in path]
    for r,s in zip(rows,rows[1:]):
        for i in range(1,len(r)):
            face(r[i-1],s[i-1],s[i],r[i],tone=tone)
    if cap:
        for row,flip in [(rows[0],False),(rows[-1],True)]:
            for i in range(1,len(row)):
                a,b=row[i-1:i+1]
                if a[:2]==b[:2]: continue
                pts=[(*a[:2],prof[0][1]),a,b,(*b[:2],prof[0][1])]
                if pts[0]==pts[1] and pts[-1]==pts[-2]: continue
                if pts[0]==pts[1]: pts.pop(0)
                if pts[-1]==pts[-2]: pts.pop()
                if len(pts)>2: face(*(pts[::-1] if flip else pts),tone=tone)

def ledge(x,y,w,h,d,b=0):
    sweep([(x-w/2,y,0,1),(x+w/2,y,0,1)],
          [(a*h,b+z*d) for a,z in mould],True)

mould=[(0,0),(0,.43),(.11,.47),(.19,.47),(.19,.55),(.27,.57),
       (.34,.56),(.44,.59),(.53,.68),(.61,.82),(.64,.92),(.72,.92),
       (.72,.85),(.78,.85),(.78,1),(.94,1),(1,.95),(1,0)]

def ring(x,y,prof,n=32,a=0,end=tau):
    # Clockwise traversal so the outside of a radial profile is on the left.
    sweep([(x,y,cos(t),sin(t)) for t in np.linspace(end,a,n+1)],prof)

def stud(x,y,z,rx,ry,d,n=10,tone=1,angle=0):
    """Half-ellipsoid in relief, raised crown with a sloped skirt."""
    def pt(i,r,t):
        u,v=rx*r*cos(tau*i/n),ry*r*sin(tau*i/n)
        return x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z+d*t
    for i in range(n):
        face(pt(i,1,0),pt(i+1,1,0),pt(i+1,.69,.69),pt(i,.69,.69),tone=tone)
        face(pt(i,.69,.69),pt(i+1,.69,.69),(x,y,z+d),tone=tone)

def lathe(x,z,prof,n=12):
    for i in range(n):
        def p(k,r,y): return x+r*sin(k*tau/n),y,z+r*cos(k*tau/n)
        for (a,r),(b,s) in zip(prof,prof[1:]):
            pts=[p(i,r,a),p(i+1,r,a),p(i+1,s,b),p(i,s,b)]
            if not r: pts.pop(0)
            if not s: pts.pop()
            face(*pts)

def leaf(x,y,u,v,w,z,d,bend=0,tone=1):
    """Stone leaf with swept tip and a sharp midrib."""
    l=hypot(u,v)
    def pt(t,a,h):
        a+=bend*sin(t*pi)
        return x+u*t-v*a/l,y+v*t+u*a/l,z+h*d
    for side in (-1,1):
        for (t,a,h),(q,c,g) in zip(blade,blade[1:]):
            pts=[pt(t,0,h),pt(q,0,g),pt(q,c*w*side,0),pt(t,a*w*side,0)]
            if not a: pts.pop()
            if not c: pts.pop(1)
            face(*(pts if side>0 else pts[::-1]),tone=tone)
blade=[(0,0,0),(.34,.86,.79),(.65,1,1),(.8,.68,.68),(1,0,0)]

def stem(points,w,z,d,tone=1):
    path=[]
    for i,(x,y) in enumerate(points):
        a,b=points[max(0,i-1)]
        c,e=points[min(len(points)-1,i+1)]
        length=hypot(c-a,e-b)
        path.append((x,y,(b-e)/length,(c-a)/length))
    sweep(path,[(-w,z),(-.45*w,z+d),(.45*w,z+d),(w,z)],tone=tone)

def data():
    points=np.array(verts,'<f4')
    idx=np.array(indices,'<u2')
    tris=points[idx]
    normal=unit(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]))
    normals=np.zeros_like(points)
    for col in idx.T:
        np.add.at(normals,col,normal)
    for a in (verts,indices): a.clear()
    t,c=np.array(uv,'<f4'),np.array(colors,'<f4')
    for a in (uv,colors): a.clear()
    return points,unit(normals),t,c,idx

# Same one-primitive GLB layout as art/fronts/mesh.py, with a tintable material.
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
    mat=dict(name='TintStone',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),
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
