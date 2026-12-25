"""Metre-scale building blocks. CCW profiles seen from the positive axis."""
from pathlib import Path
from math import pi, tau, cos, sin, sqrt, atan2, hypot, radians
import sys
import bpy
from mathutils import Vector
import numpy as np

root = Path(__file__).resolve().parent
work = root/'target'
work.mkdir(exist_ok=True)
sys.path.insert(1, str(root.parent/'astra'))
from promenade import Object

# Material family and dry colour. All families use one repeating 4 m scan of synthetic grain.
shell='0e6d9bf'
stone='0c2ad91'
concrete='0a59d90'
ash='0787674'
soil='0483326'
oak='09a5937'
wood='0653a29'
cream='0f4eedc'
red='0ae3827'
iron='12c3439'
zinc='18c989e'
steel='1cdd2cf'
brass='1d29749'
rust='194462c'
white='1f3eee3'
navy='1224254'
green='1346760'
glass='2234253'
sea='2448196'
ice='284abb8'
dark='2172834'
bulb='3ffe5a3'
signal='3ff5336'
sides=(-1,1)

def finishes():
    rng=np.random.default_rng(205)
    n=1024
    y,x=np.mgrid[0:n,0:n]/n
    grit=rng.normal(0,.019,(n,n))
    # Low-frequency patches, vertical runoff and a broken line of accumulated dust.
    for i in range(24):
        grit+=.005*np.sin(tau*(x*rng.integers(1,35)+y*rng.integers(-6,7)+rng.random()))
    grit-=np.maximum(0,np.cos(71*tau*x+.5*np.sin(8*tau*y))-.94)*(.6+.4*np.cos(tau*y))
    grit-=.16*(rng.random((n,n))<.012)
    pixels=np.ones((n,n,4),np.float32)
    pixels[:,:,:3]=np.clip(.88+grit[:,:,None],.48,1)
    image=bpy.data.images.new('QuayGrain',n,n,alpha=False)
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw=str(work/'QuayGrain.png')
    image.file_format='PNG'
    image.save()
    image.pack()
    mats=[]
    for name,rough,metal in [('ShoreStone',.78,0),('ShoreMetal',.37,.51),('ShoreGlass',.18,.34),('GlowQuay',.32,.12)]:
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        tree=mat.node_tree
        shader=tree.nodes['Principled BSDF']
        shader.inputs['Roughness'].default_value=rough
        shader.inputs['Metallic'].default_value=metal
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=image
        tree.links.new(tex.outputs[0],shader.inputs['Base Color'])
        if name.startswith('Glow'):
            shader.inputs['Emission Color'].default_value=(1,.53,.19,1)
            shader.inputs['Emission Strength'].default_value=.65
        mats.append(mat)
    return mats

def circle(x,y,z,r,n=24,ry=None,phase=0):
    return [(x+r*cos(phase+i*tau/n),y+(ry or r)*sin(phase+i*tau/n),z) for i in range(n)]

def rect(x,y,z,w,d):
    return [(x+i*w/2,y+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]

class Model(Object):
    def link(self,k,a,b):
        assert len(a)==len(b)
        for i in range(len(a)):
            self.face(k,a[i-1],a[i],b[i],b[i-1])

    def loft(self,k,rings,caps=True):
        if caps:self.face(k,*rings[0][::-1])
        for a,b in zip(rings,rings[1:]):self.link(k,a,b)
        if caps:self.face(k,*rings[-1])

    def drum(self,k,x,y,z,r,h,n=24,top=None):
        self.loft(k,[circle(x,y,z,r,n),circle(x,y,z+h,top or r,n)])

    def profile(self,k,x,y,levels,n=24):
        self.loft(k,[circle(x,y,z,r,n) for z,r in levels])

    def rod(self,k,a,b,r=.04,n=8,end=None,cap=True):
        u,v=Vector(a),Vector(b)
        assert (u-v).length>1e-5,(k,a,b)
        axis=(v-u).normalized()
        across=axis.orthogonal().normalized()
        up=axis.cross(across)
        ring=[across*cos(tau*i/n)+up*sin(tau*i/n) for i in range(n)]
        self.loft(k,[[u+p*r for p in ring],[v+p*(end or r) for p in ring]],cap)

    def line(self,k,p,r=.04,n=8):
        # Continuous bent tube, mitred at the tangent bisector.
        p=list(map(Vector,p))
        closed=(p[-1]-p[0]).length<1e-5
        edges=[(b-a).normalized() for a,b in zip(p,p[1:])]
        rings=[]
        for i,a in enumerate(p):
            u=edges[i-1] if i or closed else edges[0]
            v=edges[i] if i<len(edges) else edges[0] if closed else edges[-1]
            axis=(u+v).normalized()
            if not i:cross=axis.orthogonal().normalized()
            else:cross=(cross-axis*axis.dot(cross)).normalized()
            if cross.length<.5:cross=axis.orthogonal().normalized()
            side=axis.cross(cross)
            rings.append([a+(cross*cos(tau*j/n)+side*sin(tau*j/n))*r for j in range(n)])
        if closed:rings[-1]=rings[0]
        self.loft(k,rings,not closed)

    def beam(self,k,a,b,w,h):
        # Rectangular member. Its deep section follows local up.
        axis=(Vector(b)-Vector(a)).normalized()
        side=Vector((0,0,1)).cross(axis).normalized()
        if side.length<.5:side=Vector((1,0,0))
        up=axis.cross(side)
        self.loft(k,[[Vector(p)+side*i*w/2+up*j*h/2 for i,j,_ in rect(0,0,0,2,2)] for p in (a,b)])

    def turned(self,x,y,a,fn,*args,z=0):
        start=len(self.verts)
        fn(*args)
        c,s=cos(a),sin(a)
        for i in range(start,len(self.verts)):
            u,v,w=self.verts[i]
            self.verts[i]=(x+u*c-v*s,y+u*s+v*c,w+z)

    def finish_model(self,name,mats):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces)
        mesh.update()
        assert not mesh.validate(),name
        idx=np.array([int(k[0]) for k in self.colors])
        used,slots=np.unique(idx,return_inverse=True)
        for i in used:mesh.materials.append(mats[i])
        mesh.polygons.foreach_set('material_index',slots.astype(np.int32))
        count=np.array(list(map(len,self.faces)))
        p=np.asarray(self.verts)
        normals=np.empty(len(count)*3,np.float32)
        mesh.polygons.foreach_get('normal',normals)
        axis=np.repeat(np.abs(normals.reshape(-1,3)).argmax(1),count)
        uv=np.column_stack((np.where(axis==0,p[:,1],p[:,0]),np.where(axis==2,p[:,1],p[:,2])))
        mesh.uv_layers.new(name='Metres').data.foreach_set('uv',(uv/4).astype(np.float32).ravel())
        swatches={k:((np.array(list(bytes.fromhex(k[1:])))/255+.055)/1.055)**2.4 for k in set(self.colors)}
        rgb=np.repeat([swatches[k] for k in self.colors],count,axis=0)
        # Settled grime below the kick line and a slight shade under overhangs.
        rgb*=1-.21*np.exp(-abs(p[:,2:3])/.31)
        rgb*=np.repeat(1+.14*np.minimum(0,normals.reshape(-1,3)[:,2:3]),count,axis=0)
        color=mesh.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
        color.data.foreach_set('color',np.column_stack((rgb,np.ones(len(p)))).astype(np.float32).ravel())
        mesh.color_attributes.active_color=color
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        print(name,len(mesh.loop_triangles),[round(float(v),3) for v in p.min(0)],[round(float(v),3) for v in p.max(0)])
        return obj

def export(name,models,mats):
    objects=[m.finish_model(key,mats) for key,m in models.items()]
    path=work/(name+'.glb')
    assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',
        use_selection=True,export_vertex_color='ACTIVE',export_all_vertex_colors=True)
    path.replace(root/path.name)
    for obj in objects:bpy.data.objects.remove(obj,do_unlink=True)
