"""Street furniture for the pedestrian stretch. All dimensions in metres."""
import bpy,random
from math import cos,sin,pi,sqrt
from mathutils import Vector

class Object:
    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.colors=[]

    def face(self,k,*points):
        self.faces.append(tuple(range(len(self.verts),len(self.verts)+len(points))))
        self.verts.extend(tuple(p) for p in points)
        self.colors.append(k)

    def tube(self,k,a,b,r,sides=8,end=None):
        a,b=Vector(a),Vector(b)
        n=(b-a).normalized()
        x=n.orthogonal().normalized()
        y=n.cross(x)
        loop=[x*cos(i*2*pi/sides)+y*sin(i*2*pi/sides) for i in range(sides)]
        d=r if end is None else end
        for j,v in enumerate(loop):
            u=loop[j-1]
            self.face(k,a+u*r,a+v*r,b+v*d,b+u*d)

    def lathe(self,k,sections,n=16):
        for (z,r),(t,q) in zip(sections,sections[1:]):
            self.tube(k,(0,0,z),(0,0,t),r,n,q)

    def box(self,k,x,y,z,w,d,h):
        q=[(x+i*w/2,y+j*d/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        u=[(a,b,c+h) for a,b,c in q]
        self.face(k,*q[::-1])
        self.face(k,*u)
        for i in range(4): self.face(k,q[i-1],q[i],u[i],u[i-1])

    def finish(self,name):
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.verts,[],self.faces)
        slots=list(dict.fromkeys(self.colors))
        for k in slots: m.materials.append(k)
        m.polygons.foreach_set('material_index',[slots.index(c) for c in self.colors])
        m.update()
        assert not m.validate(), name
        return m

def furniture(material):
    iron=material('Cast iron',(.023,.026,.025),.36)
    iron.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.54
    frosted=material('Fluted diffuser',(.48,.48,.422),.24)
    gold=material('Aged bronze',(.244,.147,.058),.34)
    stone=material('Basalt',(.086,.083,.074),.37)
    wood=[material('Oiled timber',(.205+.023*i,.068+.01*i,.022+.004*i),.46) for i in range(3)]
    light=Object()
    light.lathe(iron,[(0,.177),(.04,.177),(.055,.156),(.075,.156),(.108,.127),(.41,.11),(.46,.08),(.48,.091),(.526,.09),(.54,.064),(2.69,.048),(2.72,.068),(2.79,.068),(2.85,.048),(2.96,.096),(3.0,.09)])
    for h,r in [(.56,.069),(2.69,.059),(2.8,.07),(3.59,.213)]:
        light.lathe(gold,[(h,r),(h+.014,r)])
    for side in (-1,1):
        line=[(side*x,0,z) for x,z in [(0,2.8),(.13,2.986),(.226,3.236),(.287,3.51),(.275,3.59),(.185,3.59)]]
        for a,b in zip(line,line[1:]): light.tube(iron,a,b,.021)
    light.lathe(frosted,[(2.989,.059),(3.12,.135),(3.37,.179),(3.575,.188)])
    for i in range(11):
        z=3.083+i*.047
        r=min(.191,.127+.24*(z-3.083))
        light.lathe(iron,[(z,r),(z+.01,r)])
    light.lathe(iron,[(3.553,.22),(3.585,.224),(3.613,.18),(3.667,.148),(3.714,.083),(3.725,.045),(3.746,.044),(3.76,.002)])
    bench=Object()
    for j in range(7): bench.box(wood[j%3],0,-.212+j*.074,.428,1.94,.064,.036)
    for j in range(6): bench.box(wood[(j+1)%3],0,.273+.014*j,.509+.072*j,1.94,.043,.062)
    for x in (-.753,.753):
        for y in (-.186,.191):
            bench.box(iron,x,y,0,.105,.122,.039)
            bench.tube(iron,(x,y,.02),(x,y*.58,.378),.036)
        bench.box(iron,x,0,.364,.062,.539,.064)
        bench.tube(iron,(x,.21,.392),(x,.33,.934),.027)
        path=[(x,-.216+.439*i/12,.411+.212*sin(pi*i/12)) for i in range(13)]
        for a,b in zip(path,path[1:]): bench.tube(iron,a,b,.021)
    urn=Object()
    urn.lathe(iron,[(0,.225),(.067,.225),(.099,.182),(.579,.225),(.626,.24),(.66,.24),(.678,.206),(.67,.174),(.455,.146)])
    for j in range(18):
        a=j*pi/9
        urn.tube(wood[j%3],(.183*cos(a),.183*sin(a),.1),(.227*cos(a),.227*sin(a),.597),.022,5)
    urn.lathe(iron,[(.449,.01),(.454,.147)])
    tree=Object()
    rng=random.Random(401)
    leaves=[material('Cypress',c) for c in [(.024,.047,.022),(.039,.069,.029),(.06,.092,.036),(.084,.116,.037)]]
    tree.box(stone,0,0,0,1.63,1.63,.105)
    tree.box(stone,0,0,.1,1.56,1.56,.312)
    tree.box(stone,0,0,.41,1.67,1.67,.069)
    tree.box(iron,0,0,.477,1.416,1.416,.012)
    tree.tube(wood[2],(0,0,.48),(0,0,6.45),.119,10,.021)
    # Branch sprays taper upwards. Short, angled leaf fans break the outline.
    for j in range(1100):
        h=rng.random()
        a=j*2.39996
        radius=(.16+.68*(1-h)**.53)*rng.uniform(.45,1.05)*min(1,.54+h*4)
        z=.83+5.74*h
        tip=Vector((radius*cos(a),radius*sin(a),z))
        axis=Vector((.23*cos(a),.23*sin(a),.32))
        cross=Vector((-sin(a),cos(a),0))
        center=tip-axis
        tree.face(leaves[0],(0,0,z-.66),tip-cross*.119,tip+axis*.17,tip+cross*.119)
        for i in range(8):
            p=center+axis*(.16+i*.141)+cross*rng.uniform(-.16,.16)
            u=axis*rng.uniform(.18,.63)+cross*rng.uniform(-.096,.096)
            w=(cross+Vector((cos(a),sin(a),0))*rng.uniform(-1,1))*rng.uniform(.015,.061)
            tree.face(leaves[rng.randrange(4)],p-w,p+u,p+w,p-axis*.203)
    # Street plane. Forks split at different heights and terminate in small rosettes of leaves.
    plane=Object()
    bark=material('Plane bark',(.146,.112,.078))
    canopy=[material('Plane leaf',c) for c in [(.035,.078,.014),(.088,.171,.027),(.141,.226,.049),(.218,.284,.059)]]
    plane.tube(bark,(0,0,0),(-.14,0,2.46),.216,10,.145)
    def branch(base,axis,r,level):
        p=base+axis
        plane.tube(bark,base,p,r,5,r*.62)
        if level:
            for i in range(3):
                a=rng.random()*2*pi
                t=axis*.51+Vector((cos(a),sin(a),rng.uniform(-.33,.63)))*axis.length*.5
                branch(p,t,r*.57,level-1)
        else:
            wisp=Vector((.008,.005,.005))
            for i in range(26):
                a=rng.random()*2*pi
                radius=rng.uniform(.06,.43)
                q=p+Vector((radius*cos(a),radius*sin(a),rng.uniform(-.305,.39)))
                t=rng.random()*2*pi
                dx=Vector((cos(t),sin(t),rng.uniform(-.37,.42)))*rng.uniform(.047,.121)
                dy=Vector((-sin(t),cos(t),rng.uniform(-.85,.85)))*rng.uniform(.041,.098)
                if i%4==0:
                    plane.face(bark,p-wisp,p+wisp,q)
                plane.face(rng.choice(canopy),q-dx,q+dy,q+dx,q-dy-Vector((0,0,.034)))
    for i in range(9):
        a=i*2.4
        r=rng.uniform(.44,1.56)
        branch(Vector((-.14,0,2.46)),Vector((r*cos(a),r*sin(a),rng.uniform(1.21,2.63))),.111,4)
    return [plane.finish('Plane'),light.finish('Lyre'),bench.finish('Bench'),urn.finish('Bin'),tree.finish('Cypress')]

def place(mesh,x,y,z=0,a=0):
    o=bpy.data.objects.new(mesh.name,mesh)
    bpy.context.scene.collection.objects.link(o)
    o.location=(x,y,z)
    o.rotation_euler.z=a
    return o

def arrange(material,root,export=False):
    plane,lamp,seat,bin_,tree=furniture(material)
    if export:
        objs=[place(m,0,0) for m in (plane,lamp,seat,bin_,tree)]
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(root/'Promenade.glb'),export_format='GLB',use_selection=True)
        for o in objs: bpy.data.objects.remove(o,do_unlink=True)
    for x in (-27,-16,-5,2.71,16.37): place(lamp,x,-2.35)
    for i,(x,y) in enumerate([(-17,-2.3),(-5.9,-2.21),(22.2,15.05),(21.95,25),(22.3,39.6),(-26.1,-12.6),(-11,-13.2),(-1.4,-13.3),(12.3,-15.8)]):
        t=place(plane,x,y,0,i*2.41)
        scale=.84+.156*(i%4)
        t.scale=(scale,scale,scale*.95)
    for x in (-21,-9,.49,12.73):
        place(seat,x,-2.03)
        place(bin_,x+1.44,-2.0)
    for i,(x,y) in enumerate([(-13,-2.31),(-2.52,-2.34),(9.98,-2.22),(21.91,5.7),(21.83,12.5),(21.8,21.4),(21.93,32.5)]):
        o=place(tree,x,y,0,i*pi/2)
        o.scale.z=[1.32,1.02,.89,1.27,1.53,1.19,.88][i]
    for y in (1.5,10.7,18.1,28): place(lamp,21.9,y,0,pi/2)
    place(seat,21.72,8.1,0,pi/2)
    place(bin_,21.74,9.47)

def square(material):
    rng=random.Random(25)
    m=Object()
    stone=[material('Paving',(.077+i*.006,.073+i*.006,.069+i*.006),.365) for i in range(8)]
    for surface in stone:
        nt=surface.node_tree
        co=nt.nodes.new('ShaderNodeTexCoord')
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=29
        noise.inputs['Detail'].default_value=5
        bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.36
        bump.inputs['Distance'].default_value=.003
        nt.links.new(co.outputs['Object'],noise.inputs[0])
        nt.links.new(noise.outputs[0],bump.inputs['Height'])
        nt.links.new(bump.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    light=material('Travertine',(.495,.451,.399),.54)
    dark=material('Gabbro',(.08,.085,.081),.42)
    m.box(dark,6,0,-.085,140,130,.068)
    for i in range(-38,65):
        for j in range(-44,69):
            x,y=i*.72,j*.48
            k=rng.choice(stone)
            m.face(k,(x,y,-.003),(x+.716,y,-.003),(x+.716,y+.475,-.003),(x,y+.475,-.003))
    for x in (-3.62,-3.4,22.34,22.56):
        m.box(light,x,11,-.004,.081,50,.006)
    for y in (-3.48,-3.32,-11.26,-11.1):
        m.box(light,0,y,-.004,60,.079,.006)
    for i in range(-10,11):
        for sign in (-1,1):
            x=i*3.93
            y=-7.32
            m.face(light,(x-.059,y,0),(x+.059,y,0),(x+sign*3.93+.059,y+3.93,.001),(x+sign*3.93-.059,y+3.93,.001))
            m.face(light,(x-.059,y,0),(x+sign*3.93-.059,y-3.93,.001),(x+sign*3.93+.059,y-3.93,.001),(x+.059,y,0))
        for j in range(48):
            a,b=j*pi/24,(j+1)*pi/24
            def ring(t,r): return (x+r*cos(t),y+r*sin(t),.002)
            m.face(light,ring(a,1.285),ring(a,1.37),ring(b,1.37),ring(b,1.285))
    place(m.finish('Torgovaya'),0,0)
