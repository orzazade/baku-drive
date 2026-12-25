"""Render two elevations together into one texture. Make a single distant shell."""
from pathlib import Path
from math import pi
import sys
import bpy
import numpy as np

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from preview import s,cam,eye,sun,light,bg

W=2.8
Z=16.81
# Two strips with a gap. A narrow gutter is replicated around each strip.
def bake():
    bpy.ops.import_scene.gltf(filepath=str(root/'House.glb'))
    for ob in list(bpy.context.selected_objects):
        if ob.data.name in ('Roof','Return','Chimney') or ob.location.y>13.999 or ob.location.x<.001:
            bpy.data.objects.remove(ob,do_unlink=True)
        elif ob.location.x>19.599:
            ob.location=(8*W+ob.location.y,19.6-ob.location.x,ob.location.z)
            ob.rotation_mode="XYZ"
            ob.rotation_euler=(0,0,0)
    sun.energy=.94
    light.rotation_euler=(.93,0,.36)
    bg.inputs[1].default_value=1.04
    cam.type='ORTHO'
    # 13 bay widths across the output; camera ortho width fixes vertical framing.
    cam.ortho_scale=13*W
    scale=2048/(13*W)
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.cycles.samples=5
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.resolution_x,s.render.resolution_y=2048,1024
    s.render.filepath=str(root/'target/elevation.png')
    eye.location=(6.5*W,-18,Z/2)
    eye.rotation_euler=(pi/2,0,0)
    bpy.ops.render.render(write_still=True)
    img=bpy.data.images.load(s.render.filepath)
    px=np.empty(2048*1024*4,dtype=np.float32)
    img.pixels.foreach_get(px)
    px=px.reshape(1024,2048,4)
    lo=round(512-scale*Z/2)+1
    px[:lo]=px[lo]
    px[-lo:]=px[-lo-1]
    px[:,1101:1170]=px[:,1100:1101]
    px[:,1170:1262]=px[:,1262:1263]
    px[:18,1150:1190,:3]=(.075,.069,.066)
    # A single edge texel can otherwise pick up the sky on the opposite strip.
    px[:,:2]=px[:,2:3]
    px[:,-2:]=px[:,-3:-2]
    img.pixels.foreach_set(px.ravel())
    img.save()
    img.pack()
    for ob in list(s.objects):
        if ob.type=='MESH': bpy.data.objects.remove(ob,do_unlink=True)
    return img

def wall_uv(start,end,z0=0,z1=Z):
    u,v=start/13,end/13
    b,t=[.5+(z-Z*.5)/(6.5*W) for z in (z0,z1)]
    return [(u,b),(v,b),(v,t),(u,t)]

def surface(name,verts,uv,image):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],[(k,k+1,k+2,k+3) for k in range(0,len(verts),4)])
    mesh.uv_layers.new().data.foreach_set('uv',[v for pair in uv for v in pair])
    m=bpy.data.materials.new('M_Nizami_Distance')
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.84
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.location=(-330,250)
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    mesh.materials.append(m)
    obj=bpy.data.objects.new(name,mesh)
    s.collection.objects.link(obj)
    return obj

def save(obj,path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_image_format='JPEG',export_image_quality=92,use_selection=True)
    print('EXPORTED',path.name,len(obj.data.polygons)*2,'triangles')

if __name__=='__main__':
    img=bake()
    corners=[(0,0),(7*W,0),(7*W,5*W),(0,5*W)]
    vs,uv=[],[]
    for i,(x,y) in enumerate(corners):
        a,b=corners[(i+1)%4]
        vs.extend([(x,y,0),(a,b,0),(a,b,Z),(x,y,Z)])
        uv.extend(wall_uv(8.02,12.98) if i%2 else wall_uv(.02,6.98))
    vs.extend([(x,y,Z) for x,y in corners])
    uv.extend([(.57,.006),(.574,.006),(.574,.011),(.57,.011)])
    save(surface('Nizami_Far',vs,uv,img),root/'House_Far.glb')
