"""Tries a dent on the red car in Blender, seconds for a picture: Blender -b -P tools/dents_try.py -- <out> front|wall|post|side|hard. `new` is the sum of BEND in tools/unreal_dents.py: change both."""
import bpy, sys, math, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]; out, which = A[0], A[1]
import os
FBX=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/unreal/Content/Vehicles/SportsCar/'
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ('SM_SportsCar','SM_SportsCar_Glass'): bpy.ops.import_scene.fbx(filepath=FBX+f+'.FBX')
def fr(x): return x-np.floor(x)
def h(p):
    p=fr(p*.3183099+.1)*17.; return fr(p[:,0]*p[:,1]*p[:,2]*(p.sum(1)))
def n(x):
    i=np.floor(x); f=x-i; f=f*f*(3-2*f); r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                w=(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
                r=r+w*h(i+np.array([a,b,c]))
    return r
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def new(p,a,g,k,wide):
    # Metal gives way evenly over its crush zone, and what is too long now stands up in a few big folds with sharp ridges; only the last hand's breadth is crinkled.
    v=np.array([math.cos(g),math.sin(g),0]); r=p-a; s=r@v; q=r[:,1]*v[0]-r[:,0]*v[1]; far=(48,100,170)[wide]
    slow=n(p/np.array([52,52,70])+3.7)-.5; mid=n(p/np.array([21,21,30])+9.1)-.5
    L=2.3*k+26; f=(1-ss(far*.3,far,abs(q)))*(1-ss(50,105,abs(r[:,2]))); b=s/L
    u=np.clip(1-b,0,1.2)
    d=v*(k*(1+.55*slow)*u*f)[:,None]
    side=np.clip(p[:,1]/70.,-1,1); up=np.clip((p[:,2]-40)/22.,-.35,1)
    out=np.stack([np.zeros(len(p)),side*(1-.8*np.clip(up,0,1)),up],1)
    w=(s+34*slow+9*mid+.16*q)/(L*.56)+.12                                      # not quite two folds in the zone, lying askew
    t=fr(w); tri=np.where(t<.42,t/.42,(1-t)/.58); tri=np.where(tri<.5,tri*.8,.4+(tri-.5)*1.2)      # up steeply, down slowly, a sharp ridge over a flat valley
    A=min(k,38)*.56*ss(-.02,.22,b)*(1-ss(.62,1.08,b))*f*(1+.9*slow)
    d+=out*((tri-.28)*A)[:,None]
    # second folds across the first, a third as big
    w2=(q*.8+s*.5+20*slow)/(26+.3*k); t2=fr(w2); tri2=1-abs(2*t2-1)
    d+=out*((tri2-.5)*A*.26)[:,None]
    c=np.stack([n(p/13+11),n(p/13+53),n(p/13+97)],1)-.5
    d+=c*(min(k,24)*.05*np.clip(1-b*1.8,0,1)*f)[:,None]
    d[b>1.12]=0; return d
D=dict(front=[((236,30,45),math.pi+.1,34,1)],wall=[((240,0,45),math.pi,42,2)],post=[((236,-45,40),math.pi,26,0)],side=[((-20,-98,45),math.pi/2,16,0),((236,30,45),math.pi+.1,24,1)],hard=[((236,-20,45),math.pi-.2,40,1),((150,95,45),-math.pi/2-.3,14,1)])[which.split('-')[0]]
fn = new
mats={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    m=o.data; M=np.array(o.matrix_world); P=np.array([v.co for v in m.vertices]); W=(np.c_[P,np.ones(len(P))]@M.T)[:,:3]*100
    N=sum(fn(W,np.array(a,float),g,k,w) for a,g,k,w in D); l=np.linalg.norm(N,axis=1); N*=np.minimum(1,55/np.maximum(l,1e-6))[:,None]
    Q=(np.c_[(W+N)/100,np.ones(len(P))]@np.linalg.inv(M).T)[:,:3]
    m.vertices.foreach_set('co',Q.ravel()); m.update()
    if m.has_custom_normals:
        bpy.context.view_layer.objects.active=o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for q in m.polygons: q.use_smooth=True
    for i,s in enumerate(o.material_slots):
        k=bpy.data.materials.new('x'); k.use_nodes=True; b=k.node_tree.nodes['Principled BSDF']
        body='Body' in s.name
        b.inputs['Base Color'].default_value=(.30,.004,.004,1) if body else (.02,.02,.022,1); b.inputs['Roughness'].default_value=.28 if body else .45; b.inputs['Coat Weight'].default_value=1. if body else 0; b.inputs['Metallic'].default_value=0
        if 'Glass' in o.name: b.inputs['Base Color'].default_value=(.01,.012,.014,1); b.inputs['Roughness'].default_value=.05
        o.material_slots[i].material=k
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.02)); g=bpy.data.materials.new('g'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.08,.08,.08,1); bpy.context.object.data.materials.append(g)
for y in (.93,-.93):
    for x in (1.42,-1.36):
        bpy.ops.mesh.primitive_cylinder_add(radius=.36,depth=.28,location=(x,y,.34),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(g)
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; e=w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load('/Applications/Blender.app/Contents/Resources/5.3/datafiles/studiolights/world/city.exr'); w.node_tree.links.new(e.outputs[0],w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value=.55
c=bpy.data.cameras.new('c'); c.lens=42; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.device='GPU'
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]
sc.render.resolution_x,sc.render.resolution_y=1100,620
for i,(eye,to) in enumerate([((5.2,-2.6,1.7),(1.1,0,.5)),((5.0,2.4,1.0),(1.2,0,.5))]):
    co.location=eye; co.rotation_euler=(Vector(to)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='%s-%s-%d.jpg'%(out,which,i); sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
