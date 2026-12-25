"""Qız Qalası and Qoşa Qala. All pieces built in metres with the main view towards +Y."""
from pathlib import Path
from math import sin, cos, pi, sqrt, ceil, hypot, atan2
import sys, random
import numpy as np
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from promenade import Object
out=root/'target'
out.mkdir(exist_ok=True)
rng=random.Random(784)
tau=2*pi
bpy.ops.wm.read_factory_settings(use_empty=True)

def stone_images():
    # Sixteen separate cuts of shell limestone. The last two are iron and timber.
    N=512  # 4 by 4 swatches, 2048 pixels per side
    col=np.ones((4*N,4*N,4),np.float32)
    nor=col.copy()
    colors=['695f50','7c705e','877968','958572','a39580','ac9e87','b6a58a','bcaa91',
            'c1b299','c6b79e','ccbea6','d1c2a8','dbcab0','e2cfad','292625','522d1b']
    r=np.random.default_rng(119)
    v,u=np.mgrid[:N,:N]/N
    def grit(w,h):
        a=r.normal(size=(h+1,w+1))
        x,y=u*w,v*h
        i,j=x.astype(int),y.astype(int)
        dx,dy=x-i,y-j
        return ((a[j,i]*(1-dx)+a[j,i+1]*dx)*(1-dy)+
                (a[j+1,i]*(1-dx)+a[j+1,i+1]*dx)*dy)
    for i,c in enumerate(colors):
        base=np.array(list(bytes.fromhex(c)))
        bed=grit(5,9)*6+grit(21,21)*5+grit(10,98)*2
        holes=np.maximum(0,grit(94,110)-1.26)+np.maximum(0,grit(206,202)-.92)
        grain=grit(298,304)
        tone=bed+grit(82,68)*6+grain*9-holes*52
        if i==15: tone=grit(153,3)*10+grain*3
        if i==14: tone*=.27
        tile=np.s_[i//4*N:i//4*N+N,i%4*N:i%4*N+N,:3]
        col[tile]=np.clip(((base+tone[:,:,None])/255+.055)/1.055,0,1)**2.4
        # Keep the raised grain at the same depth when changing the texel density.
        dy,dx=np.gradient(tone*.007-holes*.32+grain*.044,384/N)
        vec=np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
        nor[tile]=.5+.5*vec/np.linalg.norm(vec,axis=2,keepdims=True)
    for name,arr in [('QalaStone',col),('QalaRelief',nor)]:
        img=bpy.data.images.new(name,N*4,N*4,alpha=False)
        if name=='QalaRelief': img.colorspace_settings.name='Non-Color'
        img.pixels.foreach_set(arr.ravel())
        img.filepath_raw=str(out/(name+'.png'))
        img.file_format='PNG'
        img.save()
        img.pack()
        yield img

def finish_material():
    m=bpy.data.materials.new('M_Qala_Limestone')
    m.use_nodes=True
    nt=m.node_tree
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.84
    a,b=stone_images()
    for img in (a,b):
        node=nt.nodes.new('ShaderNodeTexImage')
        node.image=img
        source=node.outputs[0]
        if img==b:
            bump=nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(source,bump.inputs[1])
            source=bump.outputs[0]
        nt.links.new(source,bs.inputs['Normal' if img==b else 'Base Color'])
    return m

class Masonry(Object):
    def export(self,name):
        # Choose the dominant plane on each polygon, then sample one swatch.
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces)
        mesh.materials.append(stone)
        mesh.update()
        assert not mesh.validate()
        coords=np.array(self.verts,dtype=np.float32)
        idx=np.array(self.colors,dtype=int)
        count=np.fromiter(map(len,self.faces),int)
        first=np.cumsum(count)-count
        normals=np.cross(coords[first+1]-coords[first],coords[first+2]-coords[first])
        major=np.argmax(abs(normals),axis=1)
        axis=np.array([[1,2],[0,2],[0,1]])[major]
        planar=np.take_along_axis(coords,np.repeat(axis,count,axis=0),axis=1)
        low=np.minimum.reduceat(planar,first,axis=0)
        high=np.maximum.reduceat(planar,first,axis=0)
        factor=.93/np.maximum(1.28,high-low)
        start=(np.stack([idx%4,idx//4],axis=1)+.035+
               np.random.default_rng(28).random(low.shape)*np.maximum(0,.93-(high-low)*factor))
        uv=(np.repeat(start-low*factor,count,axis=0)+planar*np.repeat(factor,count,axis=0))/4
        mesh.uv_layers.new(name='Cut').data.foreach_set('uv',np.ascontiguousarray(uv,np.float32).ravel())
        bpy.ops.object.select_all(action='DESELECT')
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        print(name,len(mesh.loop_triangles),'triangles',flush=True)
        # The map importer can be reading the previous export during a rebuild.
        path=out/(name+'.glb')
        result=bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True)
        assert 'FINISHED' in result
        path.replace(root/path.name)
        bpy.data.objects.remove(obj,do_unlink=True)

    def relief(self,k,p,q,shade=0):
        # Both loops are counterclockwise when facing the stone.
        self.face(k,*q)
        for i in range(len(q)):
            self.face(max(0,k-shade),p[i-1],p[i],q[i],q[i-1])

    def cut(self,fn,a,b,z,t,k,depth=.072,wear=.018):
        # Battered, irregular face and splayed bevel. The back meets the mortar bed.
        w=min(wear,(t-z)*.18,(b-a)*.12)
        f=depth+rng.uniform(-w,w)
        p=[(a,z),(b,z),(b,t),(a,t)]
        outside=[fn(x,y,f-w*1.23) for x,y in p]
        inside=[fn(x+i*w*rng.uniform(.4,1.65),y+j*w*rng.uniform(.45,1.4),f+rng.uniform(-w*.39,w*.39))
                for (x,y),(i,j) in zip(p,[(1,1),(-1,1),(-1,-1),(1,-1)])]
        self.relief(k,outside,inside)
        base=[fn(x,y,-.009) for x,y in p]
        for i in range(4):
            self.face(max(0,k-2),base[i-1],base[i],outside[i],outside[i-1])

    def course(self,fn,a,b,z,t,k,depth=.072,width=.58,wear=.016,gap=.006):
        n=max(1,round((b-a)/width+rng.uniform(-.45,.45)))
        last=a
        for i in range(n):
            end=b if i==n-1 else a+(i+1+rng.uniform(-.245,.245))*(b-a)/n
            self.face(max(0,k-2),fn(last,z,0),fn(end,z,0),fn(end,t,0),fn(last,t,0))
            # Slowly changing tone across patches of weather and stone repairs.
            stain=sin(.65*last+z*.34)*cos(.81*z+.24*last)+.38*sin(1.44*last+.81*z)
            tint=round(k+.91*rng.gauss(0,1)+1.41*stain+.37*sin(z+last*1.64))
            self.cut(fn,last+gap*.5,end-gap*.5,z+gap*.5,t-gap*.5,max(1,min(13,tint)),depth,wear)
            last=end

    def profile(self,k,fn,points,back,front):
        p=[fn(x,z,back) for x,z in points]
        q=[fn(x,z,front) for x,z in points]
        self.relief(k,p,q)
        self.face(k,*p[::-1])

def radial(x,y,r,slope=0):
    def surface(u,z,d):
        v=r+d-z*slope
        return x+v*cos(u/r),y+v*sin(u/r),z
    return surface

def plane(x,y,angle):
    c,s=cos(angle),sin(angle)
    return lambda u,z,d:(x+u*c+d*s,y+u*s-d*c,z)

front=plane(0,0,0)

def ring(fn,r,z,t,d,e,k,segments):
    for i in range(segments):
        a,b=i*tau*r/segments,(i+1)*tau*r/segments
        m.face(k,fn(a,z,d),fn(b,z,d),fn(b,t,e),fn(a,t,e))

def gaps(fn,a,b,z,t,holes,k,depth,width):
    last=a
    for l,h in holes:
        if l>last+.04: m.course(fn,last,l,z,t,k,depth,width)
        m.face(14,fn(l,z,-.21),fn(h,z,-.21),fn(h,t,-.21),fn(l,t,-.21))
        for x,order in [(l,1),(h,-1)]:
            q=[fn(x,z,-.21),fn(x,z,depth),fn(x,t,depth),fn(x,t,-.21)]
            m.face(k-2,*q[::order])
        for H,order in [(z,1),(t,-1)]:
            q=[fn(l,H,depth),fn(h,H,depth),fn(h,H,-.21),fn(l,H,-.21)]
            m.face(k-2,*q[::order])
        last=h
    if b>last+.04: m.course(fn,last,b,z,t,k,depth,width)

def maiden():
    r=8.17
    drum=radial(0,0,r,.016)
    # The horizontal projections start twelve metres above the entrance side.
    # The skirt lets the sea side of the hill fall three metres below the pivot.
    step=.30
    for i in range(-10,94):
        z=i*step
        k=4 if i<3 else (6 if i<40 else 5)
        depth=.148 if 40<=i<86 and i%2==0 else .071
        holes=[]
        for a,base,h,w in [(-2.18,4,11,1.37),(-.57,46,5,.58),(-.67,64,3,.22),
                            (-.79,73,3,.22),(-.91,79,4,.27),(-1.02,87,4,.28),
                            (-1.42,37,3,.20),(-1.42,46,4,.21),(-1.42,56,3,.18)]:
            if base<=i<base+h:
                holes.append((a*r-w/2,a*r+w/2))
        gaps(drum,-pi*r,pi*r,z,z+step,sorted(holes),k,depth,.56)
    for z,t,d,e in [(25.84,26.04,.06,.21),(26.04,26.16,.21,.21),
                    (26.16,26.2,.21,.055),(27.46,27.63,.06,.26),
                    (27.63,27.81,.26,.26),(27.81,27.88,.26,.06),
                    (28.2,28.2,.09,-.69),(28.2,27.18,-.69,-.69)]:
        ring(drum,r,z,t,d,e,7,112)
    for i in range(112):
        a,b=i*tau*r/112,(i+1)*tau*r/112
        m.face(4,(0,0,27.18),drum(a,27.18,-.68),drum(b,27.18,-.68))
        if i%3==0: m.tube(14,drum(a,28.2,-.39),drum(a,28.83,-.39),.023)
    ring(drum,r,28.79,28.84,-.39,-.39,14,112)
    ring(drum,r,28.84,28.79,-.43,-.43,14,112)
    # Tapering spur with a rounded end and ribbed upper courses.
    for i in range(-10,92):
        z=i*step
        d=(.145 if i%2==0 else .064) if i>=40 else .071
        w=1.45 if i<40 else 1.23
        for side in (-1,1):
            def flank(u,h,depth):
                x=12.1-side*u
                return x,side*(w+(17.24-x)*.142+depth),h
            m.course(flank,-5.14,5.14,z,z+step,6 if i<40 else 5,d)
        m.course(radial(17.24,0,w),-pi*w/2,pi*w/2,z,z+step,6,d,.40)
    # Close the ledge between the broad foot and the narrower ribbed crown.
    for side in (-1,1):
        q=[(x,side*(w+(17.24-x)*.142),12.002) for x,w in
           [(7,1.2),(7,1.54),(17.24,1.54),(17.24,1.2)]]
        m.face(7,*q[::-side])
    ring(radial(17.24,0,1.45),1.45,12,12,.07,-.27,6,40)
    m.box(6,12.25,0,27.54,10.25,2.5,.07)
    for side in (-1,1):
        tri=[(7,side*1.24,27.61),(17.24,side*1.24,27.61),(7,side*2.74,27.61)]
        m.face(6,*tri[::side])
    for j in range(20):
        ang=-pi/2+j*pi/20
        m.face(6,(17.22,0,27.61),*[(17.22+1.3*cos(a),1.3*sin(a),27.61) for a in (ang,ang+pi/20)])
    # The inscription is a weathered slab. No invented historical text.
    m.cut(drum,-1.88*r-.48,-1.88*r+.48,13.55,14.85,9,.221,.012)
    door=-2.18*r
    # Fill the two corners outside the round head of the door.
    for j in range(10):
        a,b=(j-5)*.137,(j-4)*.137
        m.profile(6+j%2,drum,[(door+a,3.52+sqrt(.86**2-a*a)),
                  (door+b,3.52+sqrt(.86**2-b*b)),(door+b,4.5),(door+a,4.5)],-.18,.069)
    for j in range(14):
        x=(j-7)*.093
        top=3.52+sqrt(max(0,.65**2-(x+.047)**2))
        m.cut(drum,door+x,door+x+.092,1.19,top,15,-.063,.005)
    for j in range(19):
        a=j*pi/19
        def arc(v,l): return door+l*cos(v),3.52+l*sin(v)
        m.profile(7+j%2,drum,[arc(a,.64),arc(a,.91),arc(a+pi/19,.91),arc(a+pi/19,.64)],-.16,.108)
    for z in (1.58,2.06,3.29,3.54):
        m.profile(14,drum,[(door-.63,z),(door+.63,z),(door+.63,z+.055),(door-.63,z+.055)],-.071,-.042)
        for j in range(-4,5):
            u=door+j*.136
            m.tube(14,drum(u,z+.027,-.052),drum(u,z+.027,-.019),.018,8,.009)
    for side in (-1,1):
        for i in range(7):
            m.cut(drum,door+side*.784-.133,door+side*.784+.133,1.2+i*.33,1.527+i*.33,7,.1,.009)
        def stair(u,h): return drum(door+side*.774,h,u)
        for j in range(8):
            d=.46+.32*j
            z=1.19-.17*j
            m.tube(14,stair(d,z),stair(d,z+.91),.027)
        m.tube(14,stair(.46,2.10),stair(2.70,.91),.038)
    for j in range(7):
        d=.14+.32*j
        m.profile(3,drum,[(door-.825,-.2),(door+.825,-.2),(door+.825,1.19-.17*j),(door-.825,1.19-.17*j)],d-.32,d+.001)

def merlon(fn,u,z,w,d):
    outline=[(-.5,0),(.5,0),(.50,.43),(.44,.59),(.32,.73),(.14,.87),
             (0,.94),(-.14,.87),(-.32,.73),(-.44,.59),(-.50,.43)]
    # A slightly pointed cap, made from two courses.
    pts=[(u+x*w,z+y*w) for x,y in outline]
    m.profile(rng.randint(7,11),fn,pts,-d,.064)
    m.cut(fn,u-w*.51,u+w*.51,z,z+.21,9,.081,.011)

def turret(x):
    r=2.46
    fn=radial(x,-.05,r,.020)
    for j in range(-4,39):
        z=.27*j
        holes=[]
        if 28<=j<=31:
            w=.29 if j<31 else .165
            holes=[(r*a-w,r*a+w) for a in [-2.68,-pi/2,-.46]]
        gaps(fn,-pi*r,pi*r,z,z+.27,holes,8 if j>4 else 6,.065 if j<34 else .246,.48)
    ring(fn,r,8.8,9.17,.061,.247,9,48)
    ring(fn,r,10.53,10.53,.247,-r+.22,7,48)
    for j in range(16):
        u=tau*r*j/16
        merlon(fn,u,10.52,.695,.38)
        m.cut(fn,u-.135,u+.135,8.77,9.29,7,.295,.021)
        m.cut(fn,u-.172,u+.172,9.18,9.41,9,.306,.013)

def gateway(x):
    w=2.05
    spring=3.46
    # Intersecting circular arcs with different centres, meeting at a shallow point.
    def curve(h):
        return spring-1.16+sqrt((w+.87)**2+1.16**2-(abs(h)+.87)**2)
    for j in range(26):
        a,b=(j-13)*w/13,(j-12)*w/13
        l,h=curve(a),curve(b)
        for side in [-1,1]:
            fn=plane(x,side*1.355,pi if side>0 else 0)
            m.profile(10+j%3,fn,[(a,l),(b,h),(b,5.67),(a,5.67)],-.16,.14)
            m.profile(11-j%3,fn,[(a,l),(b,h),(b,h+.27),(a,l+.27)],.138,.184)
        for y in range(6):
            d=-1.355+y*2.71/6
            e=d+2.71/6
            m.face(6+(y+j)%3,(x+a,d,l),(x+a,e,l),(x+b,e,h),(x+b,d,h))
    for sign in [-1,1]:
        fn=plane(x+sign*(w+.06),0,-sign*pi/2)
        for j in range(-3,11):
            m.course(fn,-1.49,1.49,spring*j/11,spring*(j+1)/11,9,.06,.47,.01)
    # Stone string courses, seven deep openings, projecting brackets and a pendant.
    for side in [-1,1]:
        fn=plane(x,side*1.355,pi if side>0 else 0)
        for sign in [-1,1]:
            for j in range(-3,18):
                u=sign*(w+.34)
                m.cut(fn,u-.34,u+.34,5.67*j/18,5.67*(j+1)/18-.004,11,.145,.01)
        for j in range(3):
            m.course(fn,-2.73,2.73,5.67+.24*j,5.91+.24*j,10,.14,.66,.01)
        m.course(fn,-2.80,2.80,6.38,6.53,11,.25,.85,.011)
        for i in range(-4,4):
            u=.58*(i+.5)
            for n in range(3):
                m.cut(fn,u-.108,u+.108,6.51+.11*n,6.62+.11*n,9,.27+.107*n,.01)
            m.cut(fn,u-.109,u+.109,6.84,7.37,10,.49,.012)
        for i in range(-3,4):
            u=.58*i
            m.cut(fn,u-.191,u+.191,6.81,7.39,14,.102,.01)
        m.course(fn,-2.30,2.30,7.36,7.57,10,.5,.57,.012)
        # Small carved rosette set over each keystone.
        for j in range(8):
            a=j*pi/4
            m.tube(6,fn(0,5.81,.164),fn(.181*cos(a),5.81+.181*sin(a),.164),.023,6,.012)
    m.tube(14,(x,0,4.72),(x,0,5.31),.02)
    for z,t,r,q in [(4.52,4.57,.045,.115),(4.57,4.79,.115,.1),(4.79,4.88,.145,.025)]:
        m.tube(14,(x,0,z),(x,0,t),r,8,q)

def gates():
    for side in [-1,1]:
        fn=plane(0,side*1.355,pi if side>0 else 0)
        for i in range(-4,31):
            z=i*.26
            spans=[(-16.50,16.50)] if i>=22 else [(-16.5,-6.87),(-2.77,2.77),(6.87,16.50)]
            for a,b in spans:
                if i in (28,29):
                    holes=[(u-.064,u+.064) for u in [-15,-10,-9,-8,-2.14,-1.51,1.51,2.14,8,9,10,15]]
                    gaps(fn,a,b,z,z+.26,holes,9,.067,.50)
                else:
                    m.course(fn,a,b,z,z+.26,7 if i<6 else 9,.067,.52)
        m.course(fn,-16.50,16.50,8.06,8.18,9,.087,.61)
        for j in range(-17,18):
            merlon(fn,j*.94,8.18,.659,.39)
    m.box(7,0,0,8.08,33,2.71,.095)
    for sign in (-1,1):
        m.box(7,sign*16.487,0,-1.04,.026,2.71,9.18)
        turret(sign*13.23)
        gateway(sign*4.82)
    # Framed plaque and a recessed panel. Leave the historic lettering to a survey.
    m.box(11,0,-1.46,3.65,2.39,.24,.148)
    m.box(7,0,-1.433,4.95,.88,.056,1.12)
    for z in (4.97,5.49,6.03): m.box(9,0,-1.462,z,.9,.016,.031)
    for x in (-.425,.425): m.box(9,x,-1.462,4.97,.028,.016,1.1)

stone=finish_material()
for name,make in [('DoubleGates',gates),('MaidenTower',maiden)]:
    m=Masonry()
    make()
    m.export(name)
