"""Baku landmarks. Run in Blender. Local -Y faces the street and Z is ground height."""
import bpy, sys, random
from math import sin, cos, pi, exp, sqrt, hypot
from pathlib import Path
from mathutils import Vector
import numpy as np

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from promenade import Object
out=root/'target'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
tau=pi*2

# Eight opaque pane finishes, then metal and masonry. Every part shares this one atlas.
BLUE,SEA,ICE,NIGHT,BRONZE,HONEY,MIST,SMOKE,INK,SILVER,IVORY,GILT,SHELL,SAND,CLAY,BASALT=range(16)
def surfaces():
    n=256
    v,u=np.mgrid[:n,:n]/n
    pixels=np.ones((4*n,4*n,4),np.float32)
    colors=['417397','5591b2','81b1c4','253c52','b18047','e0ad69','7b9bab','4a6679',
            '293743','a2b2ba','dfdbd0','c19451','d0b999','b89c7b','984230','696562']
    r=np.random.default_rng(452)
    for i,key in enumerate(colors):
        base=np.array(list(bytes.fromhex(key)))
        grain=r.normal(size=u.shape)
        if i<8:
            # Spandrel shadow, roller blinds, faint interior light strip, gasket.
            tint=16*v-9+4*sin(i)+2*np.sin(10*u+i)
            tint-=26*(v>.847)+11*(v<.055)
            tint+=23*np.exp(-abs(v-.77)*120)*(abs(u-.55)<.36)
            tint-=12*(u>.92)+9*(u<.052)
            tint+=3*np.cos(119*u)*(v<.8)
            tint-=24*(np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))<.026)
        elif i<12:
            tint=grain*2+4*np.sin(6*u)+2*np.sin(80*v)
        else:
            tint=grain*7+3*np.sin(31*v+3*np.sin(6*u))+3*np.sin(14*u)
            tint+=r.normal(0,4,(8,4))[(v*8).astype(int),((u*4+.5*((v*8).astype(int)%2))%4).astype(int)]
            tint-=17*(((v*8)%1<.024)|((u*4+.5*((v*8).astype(int)%2))%1<.012))
        pixels[i//4*n:i//4*n+n,i%4*n:i%4*n+n,:3]=np.clip(((base+tint[:,:,None])/255+.055)/1.055,0,1)**2.4
    atlas=bpy.data.images.new('CaspianFinishes',4*n,4*n,alpha=False)
    atlas.pixels.foreach_set(pixels.ravel())
    atlas.filepath_raw=str(out/'CaspianFinishes.png')
    atlas.file_format='PNG'
    atlas.save()
    atlas.pack()
    mats=[]
    for key,rough,metal in [('Glass',.21,.48),('Trim',.39,.34),('Stone',.86,0)]:
        mat=bpy.data.materials.new('MBaku'+key)
        mat.use_nodes=True
        nt=mat.node_tree
        bs=nt.nodes['Principled BSDF']
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=atlas
        nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        mats.append(mat)
    return mats

class Building(Object):
    def export(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces)
        idx=np.array(self.colors)
        groups=np.where(idx<8,0,np.where(idx<12,1,2))
        used,slots=np.unique(groups,return_inverse=True)
        for i in used: mesh.materials.append(mats[i])
        mesh.polygons.foreach_set('material_index',slots.astype(np.int32))
        mesh.update()
        assert not mesh.validate(),name
        # All faces have their own loops. Quads map the complete glazing unit.
        count=np.fromiter(map(len,self.faces),int)
        uv=np.empty((len(self.verts),2),np.float32)
        starts=np.cumsum(count)-count
        for n in np.unique(count):
            mask=count==n
            a=starts[mask,None]+np.arange(n)
            keys=idx[mask]
            if n==4: coords=np.array([[0,0],[1,0],[1,1],[0,1]])
            else:
                angle=np.arange(n)*tau/n
                coords=np.stack((.5+.5*np.cos(angle),.5+.5*np.sin(angle)),axis=1)
            uv[a]=(np.stack([keys%4,keys//4],axis=1)[:,None,:]+.023+coords*.954)/4
        mesh.uv_layers.new(name='Pane').data.foreach_set('uv',uv.ravel())
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.objects.active=obj
        obj.select_set(True)
        path=out/(name+'.glb')
        assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True)
        path.replace(root/path.name)
        print('BUILT',name,len(mesh.loop_triangles),flush=True)
        bpy.data.objects.remove(obj,do_unlink=True)

def box(k,x,y,z,w,d,h): m.box(k,x,y,z,w,d,h)
def rod(k,a,b,r=.06,n=6): m.tube(k,a,b,r,n)
def quad(k,a,b,c,d): m.face(k,a,b,c,d)
def drum(k,x,y,z,r,h,n=48):
    rod(k,(x,y,z),(x,y,z+h),r,n)
    m.face(k,*[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z+h) for i in range(n)])

def grid(fn,n,h,glass=SEA,rails=INK,thick=.055,step=1,reverse=False,vertical=True):
    # u follows the frontage from left to right. v increases upwards.
    rows=[[fn(i/n,j/h) for i in range(n+1)] for j in range(h+1)]
    for j in range(h):
        for i in range(n):
            a,b,c,d=rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]
            k=glass(i,j) if callable(glass) else glass
            if reverse: quad(k,b,a,d,c)
            else: quad(k,a,b,c,d)
            if rails is None: continue
            if j%step==0: rod(rails,a,b,thick)
            if j==h-1: rod(rails,d,c,thick)
            if vertical:
                rod(rails,a,d,thick*.7)
                if i==n-1: rod(rails,b,c,thick*.7)
    return rows

def screen(a,b,z,t,glass=SEA,rows=1,pane=1.7,k=INK,w=.054):
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    grid(lambda u,v:(x+dx*u,y+dy*u,z+v*(t-z)),max(1,round(hypot(dx,dy)/pane)),rows,glass,k,w)

def curtain(corners,z,t,h,glass,trim=INK,pane=1.8):
    for j,a in enumerate(corners): screen(corners[j-1],a,z,t,glass,h,pane,trim)
    m.face(trim,*[(x,y,t) for x,y in corners])

def rect(x,y,w,d):
    return [(x+i*w*.5,y+j*d*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]

def stairs(x,y,w,steps=5):
    for j in range(steps):
        box(BASALT,x,y-.34*j,-.5,w+.58*j,.42,.5+.145*(steps-j))

def doors(x,y,z,n):
    for j in range(n):
        u=x+(j-(n-1)/2)*1.93
        for s in [-1,1]:
            box(NIGHT,u+s*.463,y,z,.92,.135,2.8)
            box(SILVER,u+s*.935,y-.084,z,.065,.13,2.84)
            box(SILVER,u+s*.135,y-.112,z+.83,.032,.05,1.1)
        box(SILVER,u,y-.066,z+2.78,1.92,.147,.082)

def tower(h,floors,L,service=False):
    # The street footprint has a scooped heel, bowed sides and a sharp nose.
    # At the top the tip sweeps away from the other two towers.
    def point(u,t):
        a=u*tau
        x=cos(a)
        y=sin(a)
        bulb=1+.092*sin(pi*min(1,t/.68))
        length=bulb*(.021+.979*(1-t**2.28)**.49)
        width=bulb*(.075+.925*(1-t**3.38)**.44)
        xx=L*(x if x>-.84 else -.84+.060*(-x-.84)/.16)
        yy=22.4*y*(1-.42*x-.20*x*x)
        # An access lane skirts the toe of the west tower, below the cantilever.
        if service and xx>18:
            xx-=(xx-18)*.69*max(0,1-(t*h/13)**3)
        # Turn the last floors into an asymmetric blade, with the lip to the outside.
        outer=L*(1+.1*sin(1.55*pi*t)-.18*t*t+.20*t**12)
        return outer+(xx-L)*length,yy*width,t*h
    def glass(i,j):
        return (SEA if j>floors*.53 else BLUE) if (i*11+j*3)%41 else MIST
    n=88
    rows=grid(point,n,floors,glass,INK,.09)
    for j in range(floors):
        for i in range(n):
            a,b=rows[j][i:i+2]
            c,d=rows[j+1][i:i+2]
            # Dark waist band and narrow light catch above each floor.
            def lift(a,b,s): return tuple((1-s)*x+s*y for x,y in zip(a,b))
            rod(SILVER,lift(a,c,.12),lift(b,d,.12),.053)
            if i in (0,1,36,37,51,52,87):
                rod(SILVER,a,c,.21)
            if i in (0,36,51):
                rod(IVORY,lift(a,b,.47),lift(c,d,.47),.26)
    for i in range(n):
        a,b=rows[0][i:i+2]
        quad(BASALT,(*a[:2],-8),(*b[:2],-8),b,a)
    m.face(SILVER,*rows[-1][:-1])
    for t in (.012,.036,.053):
        for i in range(n): rod(SILVER,point(i/n,t),point((i+1)/n,t),.135)
    for sign in [-1,1]:
        for x in [-21,-12,-3,6]:
            box(INK,x,sign*20,0,.44,3.1,6.8)

def crescent():
    # Two broad hollow legs swept over the centre. Flatten the bases at the quay.
    def section(t,s):
        # A cut ellipse bows out over the bases before it turns back towards the crown.
        phi=.31+.19*s
        a=t*(pi+2*phi)-phi
        lift=(100+60*s)/(1+sin(phi))
        return (62+26*s)*cos(a),6+lift*(sin(a)+sin(phi))
    def surface(t,v,sign):
        x,z=section(t,v)
        return x,sign*(14.3+1.9*sin(t*pi)+.5*sin(v*pi)),z
    for sign in [-1,1]:
        grid(lambda u,v:surface(u,v,sign),184,18,lambda i,j: BLUE if (j+i//12)%7 else SEA,
             INK,.067,reverse=sign<0)
        for j in range(0,185,4):
            a=j/184
            for k in range(6): rod(SILVER,surface(a,k/6,sign),surface(a,(k+1)/6,sign),.12)
        for j in range(184):
            for edge in [0,1]:
                rod(SILVER,surface(j/184,edge,sign),surface((j+1)/184,edge,sign),.46)
    for j in range(1,18):
        for i in range(0,184):
            for sign in [-1,1]:
                rod(INK,surface(i/184,j/18,sign),surface((i+1)/184,j/18,sign),.138)
    for i in [0,1]:
        grid(lambda u,v:(section(u,i)[0],(2*v-1)*(14.3+1.9*sin(u*pi)),section(u,i)[1]),
             184,14,NIGHT,SILVER,.072,reverse=i==1)
    for sign in [-1,1]: box(INK,68.15*sign,0,-4,18.44,28.6,10.1)

def socar():
    # Interlocking blades twist in opposite directions at the crown.
    for sign in [-1,1]:
        def ribbon(u,v):
            a=(u*2-1)*pi*.57
            turn=.50*sin(v*pi)-.2
            x=sign*(9+13*cos(a)+2*sin(6*v)-9*v**6)
            y=sign*(18*sin(a)+12*v**5)
            z=v*(197+sign*4+8*sin(a)*v**4)
            return x*cos(turn)-y*sin(turn),x*sin(turn)+y*cos(turn),z
        grid(ribbon,36,42,lambda i,j:SEA if j>10 else BLUE,INK,.081)
        for i in [0,1,34,35,36]:
            for j in range(42): rod(IVORY,ribbon(i/36,j/42),ribbon(i/36,(j+1)/42),.31)
        for i in range(36):
            p,q=ribbon(i/36,1),ribbon((i+1)/36,1)
            m.face(SILVER,p,q,(0,0,194))
        for u in (0,1):
            for j in range(42):
                a,b=ribbon(u,j/42),ribbon(u,(j+1)/42)
                q=[a,(0,0,194*j/42),(0,0,194*(j+1)/42),b]
                m.face(INK,*q[::1 if u==1 else -1])
    box(BASALT,0,0,-5,39,36,5.5)
    box(SILVER,0,-16,6,30,11,.78)
    doors(1,-18.8,.1,4)

def bank_new():
    for sign in (-1,1):
        def pt(u,v):
            x=(u-.5)*(47+18*(1-v)**4)
            y=sign*(16+17*(1-v)**5+3.5*sin(v*pi)+.11*x)
            return x,y,164*v
        grid(pt,28,35,lambda i,j: MIST if i in (4,5) else BLUE,SILVER,.086,reverse=sign>0)
        for i in range(0,29,2):
            for j in range(35): rod(SILVER,pt(i/28,j/35),pt(i/28,(j+1)/35),.114)
        for u in [0,1]:
            def side(a,v):
                x,y,z=pt(u,v)
                return x,y*a,z
            grid(side,10,35,SMOKE,INK,.05,reverse=(sign>0)==(u==0))
    box(INK,0,0,-5,61,58,5.3)
    box(INK,0,0,161,46.95,27,3)
    for s in [-1,1]: box(IVORY,6+5*s,-34,0,1.1,4,26)
    box(IVORY,6,-34,25,11.1,4,1.25)
    box(NIGHT,6,-32,0,9,1.1,25)
    doors(6,-33,0,3)

def hilton():
    # Rounded corners and the central panoramic lift shaft above the roof.
    box(BASALT,0,4,-5,84,17,5.15)
    def shape(u,v):
        a=tau*u
        return 42*np.sign(cos(a))*abs(cos(a))**.54,4+8.92*np.sign(sin(a))*abs(sin(a))**.68,v*94
    grid(shape,100,25,SMOKE,INK,.075)
    for j in range(26):
        for i in range(100):
            rod(SILVER,shape(i/100,j/25),shape((i+1)/100,j/25),.195 if j<23 else .285)
    box(INK,0,4,93,78,15,1.1)
    for y in (-3,11):
        grid(lambda u,v:(8.65*cos(tau*u),y+8.65*sin(tau*u),100*v),34,26,BLUE,INK,.09)
        drum(SILVER,0,y,99.6,8.93,.65)
    drum(NIGHT,0,4,95,10.2,6)
    drum(SILVER,0,4,101,10.45,.52)
    box(IVORY,0,-9,5.8,24,9,.65)
    for side in [-1,1]:
        for x in [-38,-33,-28,-23,-18,-13,13,18,23,28,33,38]:
            box(SHELL,x,4+side*9,0,.68,1.37,7.66)
            box(IVORY,x,4+side*9,7.41,1.14,1.52,.38)
        box(SHELL,0,4+side*9,7.67,77,1.59,.65)
    doors(0,-12,0,4)
    for i in (-10,10): rod(SILVER,(i,-12,0),(i,-12,5.8),.26,12)

def bank():
    box(BASALT,0,1,-5,46,38,5.1)
    box(INK,0,10,0,55,25,51)
    for i in [-1,1]:
        curtain(rect(i*26,10,14,28),0,60,15,SMOKE,INK,2.1)
        for j in [-1,1]: box(INK,26*i+5.8*j,-4,0,.6,1.2,60.15)
    curtain([(-23,-4),(-17,-19),(-10,-19),(-7,-24),(7,-24),(10,-19),(17,-19),(23,-4),(23,5),(-23,5)],6,56,14,
            lambda i,j: HONEY if i%6 else BRONZE,GILT,2.22)
    curtain(rect(0,-8,36,22),0,6,2,NIGHT,INK)
    box(INK,0,-19,5.8,33,9,.49)
    doors(0,-19.1,.58,4)
    stairs(0,-19.35,17,4)

def palace():
    # Main portico at the end of the fountains.
    start=len(m.verts)
    box(BASALT,0,0,-5,73,43,6.48)
    box(IVORY,0,5,1.45,73,35,18.6)
    box(IVORY,0,0,19.2,73.5,46.8,3.1)
    box(INK,0,-20.4,18.93,70,5.6,.28)
    box(CLAY,0,-13.5,9,69,3,10)
    screen((-34.5,-15.14),(34.5,-15.14),1.41,10.1,NIGHT,3,1.45,SILVER)
    for j in range(15):
        x=(j-7)*4.92
        box(IVORY,x,-21,1.41,.87,1.22,18)
        box(BASALT,x,-21,.75,1.06,1.36,1)
        box(SHELL,x,-21,18.4,1.04,1.7,.86)
        if j<14:
            box(INK,x+2.46,-15.29,9.95,.11,.3,8.9)
            for i in range(9):
                box(CLAY,x+.49*(i+1),-15.27,10.1,.079,.27,8.78)
    for side in (-1,1):
        box(IVORY,side*35.72,-17.6,1.35,1.68,11.3,18)
        for j in range(12): box(SILVER,side*36.55,-10+2.6*j,2,.12,.25,16.8)
    for j in [-1,0,1]: doors(j*10,-15.46,1.46,4)
    stairs(0,-21.72,65,10)
    box(BASALT,0,6,22.2,53,21,.56)
    # The narrow end faces the park. Bake the footprint into vertices, keep a unit node.
    for i in range(start,len(m.verts)):
        x,y,z=m.verts[i]
        m.verts[i]=(x*.738,y*1.49,z)

def arch(x,y,z,w,h,k=SHELL):
    r=w*.5
    # Dark inset with a real semicircular archivolt, two imposts and a keystone.
    box(NIGHT,x,y,z,w,.13,h)
    for s in (-1,1):
        box(k,x+s*(r+.095),y-.11,z,.23,.36,h)
        box(IVORY,x+s*(r+.085),y-.16,z+h-.17,.38,.51,.19)
    for j in range(12):
        a,b=j*pi/12,(j+1)*pi/12
        def p(t,rad,d):return x+rad*cos(t),y-d,z+h+rad*sin(t)
        m.face(NIGHT,(x,y-.09,z+h),p(a,r,.09),p(b,r,.09))
        quad(k,p(a,r,.32),p(a,r+.25,.32),p(b,r+.25,.32),p(b,r,.32))
        quad(SAND,p(a,r,.32),p(b,r,.32),p(b,r,.02),p(a,r,.02))
        quad(k,p(b,r+.25,.32),p(a,r+.25,.32),p(a,r+.25,.01),p(b,r+.25,.01))
    box(IVORY,x,y-.28,z+h+r-.11,.26,.24,.45)
    box(SAND,x,y-.19,z-.16,w+.67,.57,.19)
    box(INK,x,y-.1,z,.075,.16,h+r)
    box(SILVER,x,y-.11,z+h*.78,w,.12,.07)

def windows(x,y,z,w,n,levels,step=3.7,colour=SMOKE):
    for i in range(n):
        u=x+(i-(n-1)/2)*w/n
        a=min(w/n*.57,2.15)
        for j in range(levels):
            v=z+j*step
            box(colour,u,y-.05,v,a,.13,step*.66)
            box(INK,u,y-.14,v,a*.042,.10,step*.66)
            box(INK,u,y-.14,v+step*.44,a,.10,.077)
            box(IVORY,u,y-.20,v-.13,a+.37,.39,.16)
            for s in (-1,1): box(SAND,u+s*(a*.5+.08),y-.07,v,.14,.21,step*.67)

def trim(x,y,w,d,z):
    for dz,extra,h,k in [(0,.42,.36,SAND),(.34,.93,.24,SHELL),(.58,1.46,.34,IVORY)]:
        box(k,x,y,z+dz,w+extra,d+extra,h)

def rotated(x,y,angle,fn,*args):
    start=len(m.verts)
    fn(*args)
    c,s=cos(angle),sin(angle)
    for i in range(start,len(m.verts)):
        u,v,h=m.verts[i]
        m.verts[i]=x+u*c-v*s,y+u*s+v*c,h

def gov():
    # A deep open courtyard surrounded by two side wings and the main cross range.
    for x,y,w,d in [(0,22,68,15),(-41,0,15,51),(41,0,15,51)]:
        box(SAND,x,y,-5,w,d,10.6)
        box(SHELL,x,y,5.55,w,d,27.85)
        for z in (5.36,15.23,32.54): trim(x,y,w,d,z)
        for side in (-1,1):
            a=0 if not x else pi/2
            if side==1:a+=pi
            length=w if not x else d
            depth=d if not x else w
            def elevation():
                n=11 if not x else 9
                for j in range(n):
                    u=(j-(n-1)/2)*length/n
                    arch(u,-depth/2-.08,6.44,3.45,5.5)
                    for s in (-1,1):
                        v=u+s*2.24
                        rod(SHELL,(v,-depth/2-.63,6),(v,-depth/2-.63,14.9),.30,10)
                        for h in (6.12,14.48):box(IVORY,v,-depth/2-.63,h,.86,.84,.42)
                windows(0,-depth/2,17.13,length,n*2,4,3.78)
                for j in range(n*3):
                    box(SHELL,(j-(n*3-1)/2)*length/(n*3),-depth/2-.28,32.07,.59,.56,.57)
                windows(0,-depth/2,1.6,length,n*2,1,3)
            rotated(x,y,a,elevation)
    for x in (-41,41):
        for y in (-23.5,24):
            box(SAND,x,y,-5,19.5,19.5,11.1)
            box(SHELL,x,y,6,19.5,19.5,37.1)
            for h in (5.52,15.16,25.8,36.1,42.6): trim(x,y,19.5,19.5,h)
            for a in range(4):
                def bay():
                    windows(0,-9.78,1.5,18,6,1,3.1)
                    for j in [-1,0,1]:
                        for z in (6.53,16.25,27.0):
                            arch(j*5.94,-9.88,z,3.54,5.93)
                        arch(j*5.94,-9.88,37.84,2.58,2.55)
                    for j in range(10):
                        u=(j-4.5)*2
                        box(SAND,u,-10,43.5,.34,.32,1.06)
                        box(IVORY,u,-10,44.5,.51,.48,.2)
                    box(SHELL,0,-10,44.1,20.38,.29,.21)
                rotated(x,y,a*pi/2,bay)
            for sx in (-1,1):
                for sy in (-1,1):
                    u,v=x+sx*9.63,y+sy*9.35
                    box(IVORY,u,v,42,1.19,1.19,3.58)
                    m.tube(GILT,(u,v,45.58),(u,v,48.62),.33,8,.025)
    box(SAND,0,13.2,0,11,3.7,6.14)
    doors(0,11.27,0,3)
    rod(SILVER,(0,22,33),(0,22,46),.082)
    for i,k in enumerate((SEA,CLAY,SMOKE)):box(k,2.46,22,45-i*.81,4.84,.12,.82)

def university():
    # Two long perimeter facades around the inner yards.
    def range_block(length,depth,n,entry=False):
        box(BASALT,0,0,-5,length,depth,6.0)
        box(IVORY,0,0,1,length,depth,28.96)
        for z in [.85,14.34,29.55]: trim(0,0,length,depth,z)
        for a in [0,pi]:
            def front():
                windows(0,-depth/2,2,length,n,5,5.52,NIGHT)
                for i in range(n+1):
                    x=length*(i/n-.5)
                    box(SHELL,x,-depth/2-.32,1.3,.74,.84,28.68)
                    box(IVORY,x,-depth/2-.79,15.2,.48,.26,14.46)
                    box(BASALT,x,-depth/2-.72,1.3,.46,.14,13.1)
                    box(IVORY,x,-depth/2-.53,29,1.09,1.18,.73)
                if entry and a==0:
                    box(SAND,0,-depth/2-.9,0,13,2.52,14.1)
                    box(INK,0,-depth/2-2.21,.72,9,.14,11.8)
                    doors(0,-depth/2-2.35,.72,4)
                    stairs(0,-depth/2-2.48,10)
            rotated(0,0,a,front)
    rotated(0,-51,0,range_block,131,15,29,True)
    rotated(-59,0,-pi/2,range_block,117,15,26,True)
    rotated(-18,50,pi,range_block,76,15,17)
    rotated(38,-21,pi/2,range_block,52,16,12)
    rotated(28,35,pi/2+.27,range_block,38,15,9)
    rotated(-11,-2,0,range_block,89,12,18)
    # An upper wing bridges the service entrance to the university courtyard.
    box(SHELL,35,11.2,6.9,19,13,23.1)
    trim(35,11.2,19,13,29.55)
    rotated(44.5,11.2,pi/2,windows,0,0,8,12,3,4,5.52)
    for y in [5,14.8]:
        box(BASALT,36,y,-4,19,.42,11)
        box(IVORY,36,y,6.75,20,.79,.47)

def mall():
    plan=[(-55,-47),(54,-47),(54,47),(-39,47),(-37,22)]
    # Keep the mapped north-south service passage open, including the curved exit.
    curtain(plan,9,25,4,SMOKE,INK,2.25)
    for i,b in enumerate(plan):
        a=plan[i-1]
        if i in (1,3):
            side=1 if i==1 else -1
            screen(a,(22-7*side,a[1]),-5,9,NIGHT,3)
            screen((22+7*side,a[1]),b,-5,9,NIGHT,3)
        else: screen(a,b,-5,9,NIGHT,3)
    for x in [15,29]:
        box(BASALT,x,0,-5,.56,94,14)
        for y in range(-44,45,8): box(SILVER,x,y,0,.82,.81,9)
    box(BASALT,22,0,8.81,14,94,.21)
    for y in range(-44,45,8): box(IVORY,22,y,8.63,5,.32,.19)
    for j,b in enumerate(plan):
        a=plan[j-1]
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dy)
        def elevation():
            for v in (4.65,12.43,21.12):
                if v<9 and j in (1,3): continue
                box(BRONZE,0,-.32,v,length,.81,.66)
            for i in range(round(length/5.4)):
                x=length*((i+.5)/round(length/5.4)-.5)
                if j in (1,3) and abs((a[0]+b[0])/2+x*dx/length-22)<8: continue
                box(SHELL,x,-.57,0,1.34,1.44,21.21)
                box(IVORY,x,-1.31,0,.38,.1,21.31)
                box(SAND,x,-.47,20.54,2.05,1.35,1.5)
            box(SAND,0,-.34,21.82,length,1.6,.66)
            box(IVORY,0,-.12,24.74,length,1.15,.49)
        rotated((a[0]+b[0])/2,(a[1]+b[1])/2,np.arctan2(dy,dx),elevation)
    box(SHELL,-42,-41,0,22.2,15.1,26)
    for s in (-1,1): box(IVORY,-42+8.4*s,-49.1,0,1.1,2,24)
    screen((-49.7,-49.23),(-34.3,-49.23),1,23,SMOKE,6,1.6,SILVER)
    box(MIST,-42,-50,4.63,19,4.22,.22)
    for x in range(-51,-31,3):
        rod(SILVER,(x,-52.1,4.58),(x,-49.1,6.23),.039)
        box(SILVER,x,-50,4.52,.085,4.36,.17)
    for i in range(6):
        x=-28+i*5.45
        box(INK,x,-47.37,6.5,4.34,.31,12)
        box([HONEY,MIST,CLAY][i%3],x,-47.54,6.74,3.95,.09,11.46)
        box(IVORY,x,-47.61,7.2,3.58,.082,.47)
        for j in range(4):
            rod(GILT,(x-1.83,-47.66,8+j*1.8),(x+1.83,-47.66,11+j*1.8),.086)

    doors(-42,-49.44,0,5)
    box(INK,4,-3,24.95,32,48,1.4)
    for j in range(9):box(MIST,4,-21+5*j,26.36,28,3,.24)

def park():
    box(BASALT,0,0,-5,145,51,5.04)
    curtain(rect(0,0,142,52),0,13,3,SMOKE,INK)
    # Barrel-vaulted shell on the boulevard and glass lantern between the fins.
    def vault(u,v):
        x=(u-.5)*148
        a=v*pi
        return x,-28*cos(a),10+17*sin(a)
    grid(vault,60,32,lambda i,j: SEA if 20<=i<40 else SILVER,INK,.055)
    for x in [-74,74]:
        for i in range(32):
            a=i*pi/32
            p,q=vault(1 if x>0 else 0,i/32),vault(1 if x>0 else 0,(i+1)/32)
            m.face(SEA,(x,0,10),*([p,q] if x>0 else [q,p]))
            rod(IVORY,p,q,.3)
            if i%2==0: rod(INK,(x,0,10),p,.08)
    for x in (-25,25):
        for s in [-1,1]:
            box(IVORY,x,22*s,0,1.36,12,30)
            box(SILVER,x+2,23*s,0,.75,11,28)
    for s in [-1,1]:
        def entry():
            screen((-24,-27),(24,-27),0,16.5,SEA,4,1.7,SILVER)
            for j in range(8):
                x=-21+j*6
                for d in [-1,1]: rod(IVORY,(x,-28,0),(x+3*d,-28,16),.127)
            box(SILVER,0,-27.7,5.15,48,5,.54)
            doors(0,-27.25,0,6)
        rotated(0,0,pi if s>0 else 0,entry)

def buta():
    box(SAND,0,10,-5,62,73,25)
    box(BASALT,0,-36,-5,78,21,6)
    curtain(rect(0,-36,78,21),1,17,4,BLUE,GILT,1.82)
    for x,w,h in [(-28.7,20,19.5),(0,36,24),(29,20,19.5)]:
        for side in [-1,1]:
            box(SHELL,x+side*(w-2)/2,-45,0,2.48,4.7,h)
            box(GILT,x+side*(w-4.6)/2,-47,.65,.18,.86,h-.8)
        box(SHELL,x,-45,h-2.4,w,5.1,2.45)
        box(GILT,x,-47.55,h-2.66,w,.23,.29)
    screen((-16,-43),(16,-43),16.85,22,BLUE,2)
    for j in range(-5,6):
        box(SAND,5*j,47,0,1,1,18)
        arch(5*j,46.4,3,3.45,9.1)
    box(GILT,0,-47.9,5.36,23,3.6,.65)
    doors(0,-46.65,.87,5)
    stairs(0,-47.03,21,6)

def carpet():
    # Rolled roof. A series of open concentric returns at both ends of the roll.
    box(BASALT,0,-12,-5,117,22,9.41)
    curtain(rect(0,-12,116,21),4.4,13,2,SMOKE,SILVER,2)
    for j in range(8):box(SILVER,0,-23,1+j*.39,117,.63,.095)
    def roll(u,v,ext=0):
        a=-.3+v*4.1
        r=9.87+ext
        return (u-.5)*120,-9-r*cos(a),13+r*sin(a)
    grid(roll,80,32,lambda i,j:SAND if j in (2,3,15,16,29,30) else SHELL,GILT,.049)
    for j in range(13):
        # Individual diamonds and hooked carpet borders stand proud of the roof.
        for k in [0,1,2]:
            x=(j+.5)/13
            z=.205+.248*k
            for scale in [1,.73,.48,.29]:
                corners=[roll(x+a*.033*scale,z+b*.093*scale,.105) for a,b in ((-1,0),(0,-1),(1,0),(0,1))]
                for l,p in enumerate(corners): rod(GILT if scale in (.73,.29) else BASALT,corners[l-1],p,.19 if scale<1 else .131)
    for u in [0,1]:
        x=120*(u-.5)
        for i in range(48):
            a=i*tau/48
            b=(i+1)*tau/48
            def edge(t,r=9.7):return x,-9-r*cos(t),13+r*sin(t)
            p=[edge(a),edge(b)]
            m.face(NIGHT,(x,-9,13),*(p if not u else p[::-1]))
            for r in [9.85,8.8,6.4]:
                rod(GILT,edge(a,r),edge(b,r),.26)
            if i%4==0:rod(INK,(x,-9,13),p[0],.128)
    box(BASALT,-44,3,-3,31,24,7.2)
    box(BASALT,51,5,-3,16,32,7.2)
    doors(-32,-22.6,4.4,3)
    for j in range(12):box(BASALT,-32,-23-j*.31,0,9,.33,4.4-j*.18)

def airport():
    # The three roof edges curve towards the atrium. The landside is along -Y.
    corners=[(-142,-113),(142,-113),(-6,118)]
    def outline(u):
        i=min(2,int(3*u))
        a,b=corners[i],corners[(i+1)%3]
        t=u*3-i
        x,y=(a[k]*(1-t)+b[k]*t for k in (0,1))
        off=(6 if i==0 else 22)*sin(pi*t)
        length=hypot(b[0]-a[0],b[1]-a[1])
        return x-off*(b[1]-a[1])/length,y+off*(b[0]-a[0])/length
    def edge(u):
        # Smooth each of the three tips without moving the tangent edges.
        q=[outline((u+j*.003)%1) for j in range(-4,5)]
        return tuple(sum(a)/len(a) for a in zip(*q))
    def roof(u,v):
        x,y=edge(u)
        return x*(1-v),-35+(y+35)*(1-v),20+9*sin(v*pi/2)+3*cos(u*6*pi)*(1-v)**3
    def skin(u,v):
        x,y,z=roof(u,.084)
        return x,y,v*(z-1)
    grid(skin,336,5,lambda i,j: SEA if j in (1,3) else SMOKE,SILVER,.087)
    grid(lambda u,v:roof(u,v*.96),174,25,lambda i,j:MIST if j in [11,12,13] and i%8<5 else SILVER,INK,.05)
    for i in range(174):
        a,b=i/174,(i+1)/174
        p,q=roof(a,0),roof(b,0)
        m.face(SILVER,roof(a,.96),roof(b,.96),(0,-35,29))
        quad(IVORY,(p[0],p[1],p[2]-1.3),(q[0],q[1],q[2]-1.3),q,p)
        quad(INK,(q[0],q[1],q[2]-1.3),(p[0],p[1],p[2]-1.3),skin(a,1),skin(b,1))
        p,q=skin(a,0),skin(b,0)
        quad(BASALT,(*p[:2],-5),(*q[:2],-5),q,p)
    for x in (-72,-24,24,72):
        # Scalloped steel porch over the drop-off area.
        def awning(u,v):
            return x+(u-.5)*48,-113+v*14,1+10*sin(pi*u)**.62+2*v
        grid(awning,28,6,MIST,IVORY,.102)
        for j in range(28):rod(IVORY,awning(j/28,0),awning((j+1)/28,0),.38)
        doors(x,-101.8,.08,6)

def center():
    # White shell over a pleated glazed wall. Three ridges exchange height across the roof.
    def roof(u,v):
        x=193*(u-.5)
        peak=exp(-((u-.665-.09*v)/.134)**2)
        left=exp(-((u-.205+.105*v)/.18)**2)
        spread=.68+.32*sin(u*pi)
        y=-53+v*128*spread+18*sin(u*tau+.2)*(1-v)-22*v*u
        crown=6+peak*61+left*22+9*sin(u*pi)
        h=1.15+(crown-1)*max(0,sin(u*pi))**.4*(cos(v*pi*.49)**.75)
        h+=12*sin(v*pi)*exp(-((u-.32)/.22)**2)
        return x-19*v*peak,y,h
    def brow(u,v):
        x,y,z=roof(u,0)
        bend=sin(u*pi)**1.3
        return x+v*9*bend,y+v*(22+12*bend),z-(z*.92+.07)*(1-(1-v)**2)*(.37+.61*exp(-((u-.44)/.155)**2))
    def skin(u,v):
        x,y,z=brow(u,1)
        return x,y+(1-v)*1.9,z*v
    grid(roof,122,56,IVORY,SILVER,.042)
    grid(brow,122,18,IVORY,SILVER,.043,reverse=True)
    grid(skin,122,17,lambda i,j: MIST if i%9==0 else SMOKE,INK,.073)
    for i in range(122):
        a,b=i/122,(i+1)/122
        rod(IVORY,brow(a,1),brow(b,1),.48)
        for fn in [skin,roof]:
            p,q=fn(a,0 if fn==skin else 1),fn(b,0 if fn==skin else 1)
            strip=[(*p[:2],-4),(*q[:2],-4),q,p]
            m.face(IVORY if fn==roof else BASALT,*strip[::1 if fn==skin else -1])
    for u in [0,1]:
        for j in range(56):
            p,q=roof(u,j/56),roof(u,(j+1)/56)
            m.face(IVORY,*[(*p[:2],-4),(*q[:2],-4),q,p][::1 if u else -1])
    # Ramp and second fold on the foreground plaza.
    def wave(u,v):
        x=-88+u*100
        return x,-62+v*63+11*sin(pi*u),.22+17*sin(pi*u)**2*sin(v*pi)**.7*(1.2-v)
    grid(wave,62,36,IVORY,SILVER,.034)
    for u in [.46,.68,.79]:
        x,y,z=skin(u,0)
        doors(x,y-1,.05,4)
        box(IVORY,x,y-1,3.53,12,5,.36)

# OSM identifiers and estimated local +X bearings counterclockwise from east.
# The placement helper keeps all latitudes and longitudes separate from the meshes.
if __name__=='__main__':
    from catalogue import models
    mats=surfaces()
    chosen=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name,(_,_,fn,params) in models.items():
        if chosen and name not in chosen: continue
        m=Building()
        globals()[fn](*params)
        m.export(name)
