"""Driver views of the exported asset at full scale. The pavement and sky are test scenery."""
from pathlib import Path
import bpy, sys, math, random
from mathutils import Vector
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=3 if 'draft' in args else 9
s.cycles.max_bounces=3
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=95
s.view_settings.view_transform='AgX'
s.view_settings.look="AgX - Medium High Contrast"
s.view_settings.exposure=.42
sky=bpy.data.worlds.new('Caspian light')
s.world=sky
sky.use_nodes=True
nodes=sky.node_tree.nodes
bg=nodes.get('Background')
bg.inputs[1].default_value=.83
coord=nodes.new('ShaderNodeTexCoord')
xyz=nodes.new('ShaderNodeSeparateXYZ')
ramp=nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(1.22,1.37,1.59,1)
ramp.color_ramp.elements[1].color=(.13,.38,.77,1)
ramp.color_ramp.elements[1].position=.66
link=sky.node_tree.links.new
link(coord.outputs['Generated'],xyz.inputs[0])
link(xyz.outputs['Z'],ramp.inputs[0])
link(ramp.outputs[0],bg.inputs[0])
sun=bpy.data.lights.new('Sun','SUN')
sun.energy=4.8
sun.angle=.026
light=bpy.data.objects.new('Sun',sun)
s.collection.objects.link(light)
light.rotation_euler=Vector((-.61,.82,-1.02)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Driver')
eye=bpy.data.objects.new('Driver',cam)
s.collection.objects.link(eye)
s.camera=eye

def shot(name,p,q,lens,width=1440,height=960):
    eye.location=p
    eye.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam.lens=lens
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.render.filepath=str(root/('target' if 'draft' in args else 'views')/(name+'.jpg'))
    bpy.ops.render.render(write_still=True)
    print('VIEW',name,flush=True)

def material(name,c,rough=.8):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs[0].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=rough
    return m

def block(c,x,y,z,w,d,h):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2))
    o=bpy.context.object
    o.dimensions=(w,d,h)
    o.data.materials.append(c)
    return o

def ground():
    random.seed(81)
    tar=material('Asphalt',(.056,.055,.054))
    bs=tar.node_tree.nodes['Principled BSDF']
    noise=tar.node_tree.nodes.new('ShaderNodeTexNoise')
    coords=tar.node_tree.nodes.new('ShaderNodeTexCoord')
    noise.inputs['Scale'].default_value=19
    tone=tar.node_tree.nodes.new('ShaderNodeValToRGB')
    tone.color_ramp.elements[0].color=(.012,.012,.013,1)
    tone.color_ramp.elements[1].color=(.105,.105,.109,1)
    ln=tar.node_tree.links.new
    ln(coords.outputs['Object'],noise.inputs[0])
    ln(noise.outputs[0],tone.inputs[0])
    ln(tone.outputs[0],bs.inputs[0])
    road=block(tar,0,0,-.24,400,400,.09)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    grey=material('Mortar',(.152,.149,.14))
    kerb=material('Kerb',(.29,.28,.26))
    chalk=material('Paint',(.65,.598,.484))
    block(grey,9.8,7,-.16,25.4,19.8,.142)
    pavers=[material('Flag',(.265+i*.01,.248+i*.01,.219+i*.01)) for i in range(7)]
    slabs=[[] for _ in pavers]
    for i in range(31):
        for j in range(36):
            if 4<i<26 and 6<j<29: continue
            x=-2.6+(.5+i)*.8
            y=-2.7+(.5+j)*.54
            slabs[random.randrange(7)].append((x,y))
    for mat,pts in zip(pavers,slabs):
        vs=[(x+u,y+v,-.004) for x,y in pts for u,v in [(-.396,-.266),(.396,-.266),(.396,.266),(-.396,.266)]]
        m=bpy.data.meshes.new('Flags')
        m.from_pydata(vs,[],[list(range(i,i+4)) for i in range(0,len(vs),4)])
        m.materials.append(mat)
        s.collection.objects.link(bpy.data.objects.new('Flags',m))
    for i in range(25):
        block(kerb,-2.39+i*1.016,-2.82,-.154,1.01,.24,.158)
    for i in range(19):
        block(kerb,22.32,-2.186+i*1.018,-.154,.24,1.012,.158)
    for i in range(-7,7):
        block(chalk,5.6*i,-6.54,-.149,2.9,.109,.002)
        block(chalk,26.23,5.6*i,-.149,.108,2.9,.002)
    for x,y,w,d,h in [(-36,58,24,17,15),(-19,61,25,18,21),(58,52,23,24,17)]:
        block(grey,x,y,-.2,w,d,h)

def neighbours():
    # More muted versions of the same local style line the test block.
    bpy.ops.import_scene.gltf(filepath=str(root/'House_Far.glb'))
    shell=bpy.context.selected_objects[0]
    for x,y,angle,w,d,h in [(-23.55,.5,0,1.177,1.16,.9),(-42.7,-.21,0,.957,1.15,1.11),
                             (19.45,14.04,math.pi/2,.98,1.04,.88),(20.1,34,math.pi/2,1.15,.96,1.04),
                             (-38.1,22,0,1.42,1.25,1.23),(-10,23.5,0,1.1,1,1.46),
                             (54,21,math.pi,.78,.88,.96),(38,40,0,1.1,1.2,1.34),
                             (15,-30,math.pi,1.21,1,.95),(35,-31,math.pi,1,1,1.1)]:
        o=bpy.data.objects.new('Distant',shell.data)
        s.collection.objects.link(o)
        o.location=(x,y,-.16)
        o.rotation_euler.z=angle
        o.scale=(w,d,h)
    # Close the sightlines with stepped blocks and set-back upper floors.
    for i,(x,y,h) in enumerate([(-42,-26,1.29),(-44,-6,1.09),(-45,14,1.54),
                              (55,50,1.27),(36,52,.93),(17,52,1.17),(-24,14.5,1.47),
                              (-49,-45,1.71),(62,18,1.32),(62,38,1.05),(62,58,1.23)]):
        o=bpy.data.objects.new('End block',shell.data)
        s.collection.objects.link(o)
        o.location=(x,y,-.17)
        o.rotation_euler.z=math.pi/2 if x<0 else 0
        o.scale=(1.01,.91,h)
    bpy.data.objects.remove(shell,do_unlink=True)

if __name__=='__main__':
    bpy.ops.import_scene.gltf(filepath=str(root/'House.glb'))
    house=list(bpy.context.selected_objects)
    sys.path.insert(0,str(root))
    from promenade import arrange,square
    neighbours()
    promenade='promenade' in args
    if promenade:
        square(material)
        arrange(material,root,True)
        light.rotation_euler=Vector((.52,.84,-.82)).to_track_quat('-Z','Y').to_euler()
        sun.energy=6.1
        s.view_settings.exposure=.53
    else:
        ground()
        arrange(material,root)

    proxy=block(material('Grey',(.39,.38,.36)),9.8,7,0,19.6,14,16.81)
    views={'corner':((32,-18,1.27),(12,4,8.37),24),
           'shop':((7.56,-5.4,1.27),(5.53,0,2.63),24),
           'front':((10,-23,1.27),(10,0,8.44),27),
           'side':((38,5.3,1.27),(19.6,7,8.4),22)}
    if promenade:
        views={'promenade':((30.6,-14.3,1.46),(14,3.05,7.61),21),
               'walk':((21.5,-9.2,1.48),(7.7,0,4.47),23)}
    for key,(p,q,lens) in views.items():
        if 'only' in args and key not in args: continue
        # Keep shade from the opposite pavement, clear the frontal inspection view.
        for obj in s.objects:
            if obj.type=='MESH' and obj.data.name=='Plane':
                obj.visible_camera=not (key=='front' and obj.location.y < -10)
        if 'draft' in args and key not in ('corner','shop','promenade','walk'): continue
        for grey in [False,True]:
            if grey and ('draft' in args or promenade): continue
            if grey: s.cycles.samples=4
            elif 'draft' not in args: s.cycles.samples=9
            proxy.hide_render=not grey
            for obj in house: obj.hide_render=grey
            shot(key+('_grey' if grey else ''),p,q,lens,*((870,580) if 'draft' in args else (1536,1024)))
    print('PREVIEWS OK')
