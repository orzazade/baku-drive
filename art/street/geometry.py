"""Closed sections in metres. Front = -Y, upright = +Z. Each Piece owns exactly one mesh."""
import json
from pathlib import Path
from math import cos,sin,pi,tau
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent
regions=json.loads((root/'target/regions.json').read_text())
steel='969b9b'
iron='30353a'
black='1b2023'
trim='c3c5c0'
brass='b18a53'

def linear(c):
    return tuple((v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in bytes.fromhex(c))

def material(name):
    if name in bpy.data.materials:return bpy.data.materials[name]
    mat=bpy.data.materials.new(name)
    mat.use_backface_culling=True
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value={'Steel':.38,'Lens':.16,'Paint':.49,'Stone':.82,'Print':.62}.get(name,.28)
    bs.inputs['Metallic'].default_value=.61 if name=='Steel' else 0
    if name.startswith('Glow'):
        c={'GlowGreen':'00e6a0','GlowAmber':'ffa318','GlowRed':'ff3228','GlowLamp':'ffe3af'}[name]
        for k in ('Base Color','Emission Color'):bs.inputs[k].default_value=(*linear(c),1)
        bs.inputs['Emission Strength'].default_value=2.3 if name!='GlowLamp' else .5
    else:
        tex=nt.nodes.new('ShaderNodeTexImage')
        image={'Print':'Lettering','Globe':'Globe','Sea':'Sea','Ads':'Ads'}.get(name,'Patina')
        tex.image=bpy.data.images.load(str(root/'target'/f'{image}.png'),check_existing=True)
        nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
        if name=='Globe':
            compare=nt.nodes.new('ShaderNodeMath')
            compare.operation='GREATER_THAN'
            compare.inputs[1].default_value=.45
            nt.links.new(tex.outputs['Alpha'],compare.inputs[0])
            nt.links.new(compare.outputs[0],bs.inputs['Alpha'])
    return mat

def circle(n,phase=0):
    return [(cos(phase+tau*i/n),sin(phase+tau*i/n)) for i in range(n)]

def rounded(w,h,r,n=3):
    if not r:return [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    return [(sx*(w/2-r)+r*cos((j+i/n)*pi/2),sy*(h/2-r)+r*sin((j+i/n)*pi/2))
            for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for i in range(n+1)]

class Piece:
    def __init__(self,name,solid=True):
        self.name=name
        self.verts=[]
        self.faces=[]
        self.surfaces=[]
        self.uv=[]
        self.colors=[]
        self.lamps=[]
        self.solid=solid

    def face(self,pts,c,mat='Steel',uv=None):
        pts=list(map(Vector,pts))
        n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized()
        if uv is None:
            # Project in metres so accumulated dust has the same scale across the kit.
            uv=[((x if abs(n.y)>.5 else y)*.42,z*.42) if abs(n.z)<.8 else (x*.42,y*.42) for x,y,z in pts]
        self.uv.extend(uv)
        self.faces.append(tuple(range(len(self.verts),len(self.verts)+len(pts))))
        self.verts.extend(pts)
        self.surfaces.append(mat)
        rgb=linear(c)
        for p in pts:
            dust=max(0,1-max(0,p.z)/.54) if mat not in ('Print','Lens') and not mat.startswith('Glow') else 0
            self.colors.append((*[v*(1-dust*.28)+dust*k for v,k in zip(rgb,(.013,.009,.005))],1))

    def shell(self,c,rings,mat='Steel',print_name=None):
        self.face(rings[0][::-1],c,mat)
        advert=print_name in ('Ads','AdsBack')
        for a,b in zip(rings,rings[1:]):
            for i in range(len(a)):
                self.face([a[i-1],a[i],b[i],b[i-1]],c,mat)
        if advert:
            # One of the 16 cells of Ads.png, two beside each other in eight rows; the game moves the board on to a cell of its own. A narrower board shows its middle.
            pts,back=rings[-1],print_name=='AdsBack'
            lo,_,base=map(min,zip(*pts)); hi,_,top=map(max,zip(*pts))
            part=min(1,(hi-lo)/(top-base)/2)
            uv=[]
            for a,_,z in pts:
                u=(hi-a if back else a-lo)/(hi-lo)
                uv.append(((.5+(u-.5)*part+back)/2,1-((top-z)/(top-base)+2*back)/8))
            self.face(pts,'ffffff','Ads',uv)
        elif print_name:
            x,y,w,h=(0,0,2048,2048) if print_name=='Sea' else regions[print_name]
            pts=rings[-1]
            if print_name=='Tread':pts=[(a,0,b) for a,b,_ in pts]
            lo,_,base=map(min,zip(*pts))
            hi,_,top=map(max,zip(*pts))
            uv=[((x+w*(a-lo)/(hi-lo))/2048,1-(y+h*(top-z)/(top-base))/2048) for a,_,z in pts]
            self.face(rings[-1],'ffffff','Sea' if print_name=='Sea' else 'Print',uv)
        else:self.face(rings[-1],c,mat)

    def post(self,c,x,y,profile,n=16,mat='Steel'):
        self.shell(c,[[(x+a*r,y+b*r,z) for a,b in circle(n)] for z,r in profile],mat)

    def tube(self,c,a,b,r,n=10,end=None,mat='Steel'):
        a,b=Vector(a),Vector(b)
        axis=(b-a).normalized()
        u=axis.orthogonal().normalized()
        v=axis.cross(u)
        self.shell(c,[[p+radius*(u*x+v*y) for x,y in circle(n)] for p,radius in [(a,r),(b,end or r)]],mat)

    def box(self,c,x,y,z,w,d,h,mat='Steel',r=0):
        self.shell(c,[[(x+a,y+b,t) for a,b in rounded(w,d,r)] for t in [z,z+h]],mat)

    def plate(self,c,x,y,z,w,h,d,mat='Steel',r=0,art=None,outline=None):
        # Centre, width, height, thickness. Frontmost face carries the print.
        shape=outline or rounded(w,h,r)
        self.shell(c,[[(x+a,t,z+b) for a,b in shape] for t in [y+d/2,y-d/2]],mat,art)

    def finish(self):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts,[],self.faces)
        slots=list(dict.fromkeys(self.surfaces))
        for k in slots:mesh.materials.append(material(k))
        mesh.polygons.foreach_set('material_index',[slots.index(s) for s in self.surfaces])
        uv=mesh.uv_layers.new()
        uv.data.foreach_set('uv',[x for p in self.uv for x in p])
        col=mesh.color_attributes.new(name='Finish',type='FLOAT_COLOR',domain='CORNER')
        col.data.foreach_set('color',[x for p in self.colors for x in p])
        mesh.color_attributes.active_color=col
        mesh.update()
        assert not mesh.validate(),self.name
        obj=bpy.data.objects.new(self.name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        lo=list(map(min,zip(*self.verts)))
        hi=list(map(max,zip(*self.verts)))
        return dict(height=round(hi[2],4),width=round(hi[0]-lo[0],4),depth=round(hi[1]-lo[1],4),
                    bounds=[[round(v,4) for v in row] for row in (lo,hi)],solid=self.solid,
                    lamps=[[round(k,4) for k in v] for v in self.lamps])

    def bend(self,c,path,r,n=8,mat='Steel',axis=(1,0,0)):
        """Sweep a pipe in a plane with a fixed normal."""
        pts=list(map(Vector,path))
        rings=[]
        u=Vector(axis)
        for i,p in enumerate(pts):
            tangent=pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]
            v=tangent.cross(u).normalized()
            rings.append([p+r*(u*a+v*b) for a,b in circle(n)])
        self.shell(c,rings,mat)
