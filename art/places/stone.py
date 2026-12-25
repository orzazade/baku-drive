"""Small masonry workshop. Coordinates in the current frontage, depth towards -Y."""
import bpy
import numpy as np
import sys
from math import sin,cos,pi,tau,hypot,sqrt,atan2,dist
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from contextlib import contextmanager
from sites import root,centre
sys.path.insert(0,str(root.parent/'astra'))
from promenade import Object

cream='efdfbd'
light='fff4dc'
stone='d6bb91'
sand='c3a67b'
ash='918572'
dark='352f2a'
wood='693f2a'
slate='586066'
gold='dfa64d'
brick='a14e38'
blue='246887'
yellow='eabc55'
glass='395061'
sky='66808d'
tile='2887a0'
metal='373c42'

def finishes():
    # Shared 5 m ashlar courses, plaster, reflection with blinds, glazed eight-point stars.
    n=1024
    v,u=np.mgrid[:n,:n]/n
    rng=np.random.default_rng(969)
    mats=[]
    for name,roughness in [('Ashlar',.87),('Plaster',.69),('Pane',.23),('Faience',.38)]:
        noise=rng.normal(size=u.shape)
        runoff=np.sin(u*tau*43+np.sin(19*v))**16*(.5+.5*np.cos(u*83))
        a=237+noise*4+4*np.sin(8*pi*u+np.sin(v*tau*5))+3*np.sin(22*pi*v)-7*runoff
        if name=='Ashlar':
            row=v*12
            col=u*6+np.floor(row)*.5
            seam=np.minimum(abs(row-np.round(row)),2*abs(col-np.round(col)))
            a+=rng.normal(0,6,(12,6))[row.astype(int),col.astype(int)%6]
            a-=37*(seam<.015)+8*(seam<.032)+14*(noise>1.8)
            a+=10*((row%1)>.97)
        if name=='Pane':
            a=185+54*v+14*np.cos(u*tau*19)+9*np.cos(u*tau*7)+noise*2
            a-=35*(v>.84)+42*(v<.1)+33*(u<.06)+26*(u>.93)
            a+=24*(u+.35*v>.89)+14*np.sin(u*21+v*3)
        pixels=np.ones((n,n,4),np.float32)
        pixels[:,:,:3]=np.clip(a[:,:,None]/255,0,1)**2.2
        if name=='Faience':
            x,y=u*8%1-.5,v*8%1-.5
            star=np.maximum(np.maximum(abs(x),abs(y)),(abs(x)+abs(y))*.7071)
            ring=np.minimum(abs(star-.39),abs(star-.16))
            pixels[:,:,:3]*=np.where((ring<.025)[:,:,None],[1,.80,.41],
                np.where(((star<.15)|(star>.39))[:,:,None],[.04,.38,.43],[.015,.09,.21]))
        image=bpy.data.images.new('Places'+name,n,n,alpha=False)
        image.pixels.foreach_set(pixels.ravel())
        image.filepath_raw=str(root/'target'/(name+'.jpg'))
        image.file_format='JPEG'
        image.save()
        image.pack()
        mat=bpy.data.materials.new('Places'+name)
        mat.use_nodes=True
        nt=mat.node_tree
        shader=nt.nodes['Principled BSDF']
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=image
        nt.links.new(tex.outputs[0],shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value=roughness
        mats.append(mat)
    return mats

class Workshop(Object):
    frame=(0,0,1,0)
    def face(self,k,*pts):
        x,y,c,s=self.frame
        super().face(k,*[(x+c*u-s*v,y+s*u+c*v,z) for u,v,z in pts])

    def save(self,name,mats):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces)
        mesh.update()
        assert not mesh.validate()
        for mat in mats: mesh.materials.append(mat)
        uv=[]
        colors=[]
        for poly,key,face in zip(mesh.polygons,self.colors,self.faces):
            k=key if isinstance(key,str) else key[0]
            group=(key[1] if isinstance(key,tuple) else
                   2 if k in (glass,sky) else 3 if k==tile else 0 if k in (stone,sand,brick,ash) else 1)
            poly.material_index=group
            color=np.array(list(bytes.fromhex('ffffff' if group==3 else k)))/255
            color=np.where(color<.04045,color/12.92,((color+.055)/1.055)**2.4)
            # Planar projection keeps the seam size constant across long and short walls.
            a,b,h=poly.normal
            d=hypot(a,b)
            coords=[((x*-b+y*a)/d,z) if d>.35 else (x,y) for x,y,z in (self.verts[i] for i in face)]
            l,r=min(u for u,v in coords),max(u for u,v in coords)
            low,high=min(v for u,v in coords),max(v for u,v in coords)
            for i,(u,v) in zip(face,coords):
                if group==2:
                    uv.append(((u-l)/max(.001,r-l),(v-low)/max(.001,high-low)))
                else:
                    scale=2.2 if group==3 else 5.
                    uv.append((u/scale,v/scale))
                z=self.verts[i][2]
                grime=max(0,1-z/2.2)*(.19+.04*cos(u*3)+.03*sin(u*13))
                colors.append((*((1-grime)*color),1.))
        mesh.uv_layers.new(name='Stone').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
        attr=mesh.color_attributes.new(name='Patina',type='FLOAT_COLOR',domain='POINT')
        attr.data.foreach_set('color',np.asarray(colors,np.float32).ravel())
        mesh.color_attributes.active_color=attr
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.objects.active=obj
        obj.select_set(True)
        path=root/'target'/(name+'.glb')
        assert bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
            export_vertex_color='ACTIVE',export_image_format='JPEG',export_jpeg_quality=89)=={'FINISHED'}
        print('BUILT',name,len(mesh.loop_triangles),tuple(round(x,2) for x in obj.dimensions),flush=True)
        assert len(mesh.loop_triangles)<60000
        path.replace(root/path.name)
        bpy.data.objects.remove(obj,do_unlink=True)

m=Workshop()
def reset():
    m.__init__()
    m.frame=(0,0,1,0)

@contextmanager
def frame(x,y,angle=0):
    prev=m.frame
    a,b,c,s=prev
    m.frame=(a+x*c-y*s,b+x*s+y*c,c*cos(angle)-s*sin(angle),s*cos(angle)+c*sin(angle))
    try:yield
    finally:m.frame=prev

def edge(a,b):
    return frame((a[0]+b[0])/2,(a[1]+b[1])/2,atan2(b[1]-a[1],b[0]-a[0]))

def row(w,n):
    return [w*((i+.5)/n-.5) for i in range(n)]

def box(k,x,y,z,w,d,h,omit=''):
    assert min(w,d,h)>0
    q=[(x+i*w/2,y+j*d/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    p=[(x,y,z+h) for x,y,z in q]
    if 'u' not in omit and z>.001:m.face(k,*q[::-1])
    if 't' not in omit:m.face(k,*p)
    for i,side in enumerate('frbl'):
        j=(i+1)%4
        if side not in omit:m.face(k,q[i],q[j],p[j],p[i])

def slab(k,x,y,z,w,h,d):
    box(k,x,y-d/2,z,w,d,h,'b')

def rod(k,a,b,r=.05,n=6):
    m.tube(k,a,b,r,n)

def lathe(k,x,y,profile,n=16,cap=True):
    rings=[[(x+r*cos(tau*j/n),y+r*sin(tau*j/n),z) for j in range(n)] for z,r in profile]
    for p,q in zip(rings,rings[1:]):
        for i in range(n):m.face(k,p[i-1],p[i],q[i],q[i-1])
    if cap:m.face(k,*rings[-1])

def column(x,y,z,h,r,k=cream,n=12):
    lathe(k,x,y,[(z,1.55*r),(z+.12*h,1.55*r),(z+.14*h,1.15*r),(z+.17*h,r),
        (z+.85*h,.84*r),(z+.87*h,1.12*r),(z+.9*h,r),(z+.966*h,1.54*r),(z+h,1.54*r)],n)

def winding(p):
    return sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))

def shell(p,h,k=stone,holes=(),roof=slate):
    rings=[]
    for j,ring in enumerate([p,*holes]):
        q=ring if (winding(ring)>0)==(j==0) else ring[::-1]
        rings.append([Vector((x,y,h)) for x,y in q])
        for a,b in zip(q,q[1:]+q[:1]):
            m.face(k,(*a,0),(*b,0),(*b,h),(*a,h))
    v=sum(rings,[])
    for i,j,l in tessellate_polygon(rings):
        a,b,c=v[i],v[j],v[l]
        if (b-a).cross(c-a).z<0:b,c=c,b
        m.face(roof,a,b,c)

def sides(p,skip=()):
    for i,a in enumerate(p):
        if i in skip:continue
        b=p[(i+1)%len(p)]
        if winding(p)<0:a,b=b,a
        with edge(a,b):yield i,dist(a,b)

def band(x,y,z,w,d=.36,k=cream):
    for off,h,depth,tone in [(0,.11,.68,sand),(.11,.18,.88,k),(.29,.095,1,k)]:
        slab(tone,x,y,z+off,w,h,depth*d)

def pane(x,y,z,w,h,k=glass,trim=cream,detail=True):
    slab(k,x,y,z,w,h,.045)
    if not detail:return
    for s in (-1,1):
        slab(trim,x+s*(w/2+.065),y,z-.08,.13,h+.16,.16)
    slab(trim,x,y,z-.16,w+.48,.16,.3)
    slab(trim,x,y,z+h,w+.36,.15,.22)
    slab(dark,x,y-.045,z,.06,h,.05)
    slab(dark,x,y-.05,z+h*.68,w,.067,.055)

def returns(p,h,skip=(),floors=3,pitch=3.8,k=cream):
    for i,w in sides(p,skip):
        if w<2:continue
        slab(ash,0,0,0,w,.64,.12)
        band(0,0,h-.35,w,.29,k)
        n=int(w/pitch)
        for j in range(floors):
            fh=(h-1)/floors
            if j:slab(k,0,0,j*fh+.35,w,.13,.15)
            for x in row(w,n):
                pane(x,0,1+j*fh,min(1.6,pitch*.46),fh*.62,sky if (int(x)+j)%7==0 else glass,k,j==0 or w>25)

def steps(x,y,w,n=4):
    for j in range(n):
        box(ash if j%2 else sand,x,y-.16-j*.32,0,w+j*.45,.32,.15*(n-j),'bu')

def door(x,y,z,w,h):
    slab(wood,x,y,z,w,h,.085)
    for s in [-1,1]:
        u=x+s*w*.25
        for a,b in [(.08,.27),(.41,.49)]:
            slab(dark,u,y-.085,z+h*a,w*.4,h*b,.042)
            slab(wood if a<.2 else glass,u,y-.127,z+h*a+.082,w*.4-.15,h*b-.164,.028)
        slab(gold,x+s*.115,y-.16,z+.89,.042,.48,.066)
        slab(dark,x+s*w*.5,y-.06,z,.12,h,.17)
    slab(gold,x,y-.09,z,.036,h,.043)
    slab(wood,x,y-.08,z+h,w+.18,.105,.14)

def strip(k,path,outer,y,depth):
    # Curves run left to right over a door, outer path is above.
    for a,b,c,d in zip(path,path[1:],outer[1:],outer):
        def at(p,v):return (p[0],v,p[1])
        m.face(k,*[at(p,y-depth) for p in (a,b,c,d)])
        m.face(k,at(a,y),at(b,y),at(b,y-depth),at(a,y-depth))
        m.face(k,at(d,y-depth),at(c,y-depth),at(c,y),at(d,y))

def arch(x,y,z,w,h,rise=None,point=False,k=cream,fill=glass,depth=.34,rim=.19,n=16):
    rise=rise if rise is not None else w*(.77 if point else .5)
    spring=z+h-rise
    assert spring>z,(w,h,rise)
    def curve(d):
        pts=[(x-w/2-d,z)]
        for j in range(n+1):
            a=pi*j/n
            v=sin(a)
            if point:v=1.4*v/(1+.4*v)*(1-.28*abs(cos(a)))
            pts.append((x-(w/2+d)*cos(a),spring+(rise+d)*v))
        return pts+[(x+w/2+d,z)]
    inner=curve(0)
    if fill:m.face(fill,*[(a,y-.015,b) for a,b in reversed(inner)])
    strip(k,inner,curve(rim),y,depth)
    strip(light if k==cream else k,curve(rim),curve(rim+.067),y,depth+.065)

def wheel(x,y,z,r,k=cream,n=24,fill=dark):
    def circle(d):return [(x-d*cos(tau*i/n),z+d*sin(tau*i/n)) for i in range(n+1)]
    if fill:m.face(fill,*[(a,y-.016,b) for a,b in circle(.86*r)[:-1][::-1]])
    strip(k,circle(.85*r),circle(r),y,.11)

def rose(x,y,z,r,n=8):
    wheel(x,y,z,r)
    for i in range(n):
        a=i*tau/n
        wheel(x+.54*r*cos(a),y-.04,z+.54*r*sin(a),.23*r,cream,8,None)
        rod(cream,(x,y-.1,z),(x+.42*r*cos(a),y-.1,z+.42*r*sin(a)),.045,5)
    wheel(x,y-.1,z,.24*r,gold,10)
