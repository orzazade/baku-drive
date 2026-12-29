"""Long soft sources and a concrete gallery for seeing the curvature of the paint."""
import bpy
from mathutils import Vector


def setup(scene):
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.81
    scene.world=bpy.data.worlds.new('Fill')
    scene.world.color=(.075,.091,.122)
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    scene.cycles.denoising_prefilter='ACCURATE'

    def surface(name,rgb,rough,grain=0):
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        shader=nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=(*rgb,1)
        shader.inputs['Roughness'].default_value=rough
        if grain:
            tc=nodes.new('ShaderNodeTexCoord')
            tex=nodes.new('ShaderNodeTexNoise')
            tex.inputs['Scale'].default_value=grain
            tex.inputs['Detail'].default_value=5
            links.new(tc.outputs['Object'],tex.inputs[0])
            bump=nodes.new('ShaderNodeBump')
            bump.inputs['Distance'].default_value=.002
            bump.inputs['Strength'].default_value=.24
            links.new(tex.outputs[0],bump.inputs['Height'])
            links.new(bump.outputs[0],shader.inputs['Normal'])
            ramp=nodes.new('ShaderNodeValToRGB')
            for el,t,m in zip(ramp.color_ramp.elements,(.21,.81),(.68,1.25)):
                el.position=t
                el.color=(*[v*m for v in rgb],1)
            links.new(tex.outputs[0],ramp.inputs[0])
            links.new(ramp.outputs[0],shader.inputs[0])
        return mat

    def panel(mat,centre,dims):
        bpy.ops.mesh.primitive_cube_add(size=1,location=centre)
        ob=bpy.context.object
        ob.dimensions=dims
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.data.materials.append(mat)
        return ob

    def light(pos,aim,w,h,power,rgb):
        data=bpy.data.lights.new('Softbox','AREA')
        data.energy=power
        data.color=rgb
        data.shape='RECTANGLE'
        data.size=w
        data.size_y=h
        ob=bpy.data.objects.new('Softbox',data)
        scene.collection.objects.link(ob)
        ob.location=pos
        ob.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()

    floor=surface('Sealed concrete',(.047,.052,.062),.32,15)
    steel=surface('Louvres',(.027,.031,.037),.41)
    stone=surface('Limestone',(.215,.207,.193),.68,4)
    coal=surface('Expansion joints',(.006,.008,.014),.49)
    strip=surface('Transom',(.84,.87,.89),.32)
    glow=strip.node_tree.nodes['Principled BSDF']
    glow.inputs['Emission Color'].default_value=(.78,.885,1,1)
    glow.inputs['Emission Strength'].default_value=4
    panel(floor,(0,0,-.126),(42,44,.25))
    for i in range(-4,5):
        panel(coal,(i*3+.85,0,-.001),(.006,40,.001))
        panel(coal,(0,i*3+.475,-.001),(40,.006,.001))
    for sign in (-1,1):
        x=sign*8
        panel(steel,(x,0,3),(.21,38,6))
        for i in range(-11,12):
            y=1.6*i
            if i%7 in (1,2,3,4):
                panel(stone,(x-sign*.157,y,2.98),(.17,1.59,5.62))
            else:
                for u in range(8):
                    panel(steel,(x-sign*.221,y-.75+u*.20,3),(.19,.072,6))
                panel(strip,(x-sign*.145,y,3.25),(.04,1.545,.085))
        panel(coal,(x-sign*.15,0,.074),(.22,38,.145))
        panel(steel,(0,sign*16,3),(22,.2,6))
        panel(strip,(0,sign*15.84,2.4),(15,.062,.08))
    # A large ceiling silk and a pair of narrow strips trace the crowns.
    # Turn the long edges parallel to the car, like a real drive-in studio.
    light((-.55,-.36,5.9),(0,0,.4),2.23,7.55,484,(.86,.91,1))
    light((-4.95,1.7,3.25),(0,.1,.65),7.4,.49,812,(.76,.876,1))
    light((2.9,4.6,2.25),(0,.5,.71),5.3,.41,728,(1,.857,.65))
    light((-2.7,-5.7,1.34),(0,-1,.416),3.62,.42,308,(.97,.945,.882))
    light((4.55,-.2,2.45),(0,0,.74),8.7,.33,264,(.85,.92,1))
    light((4.8,-4.6,1.28),(0,-1,.25),1.95,1.23,146,(1,.948,.872))
    light((-5.6,0,5.1),(-7.7,0,.62),12,1.43,220,(1,.835,.685))
    # Dark cards cut a clean horizon into the paint, even over the curved shoulder.
    for x in (-5.35,5.35):
        flag=panel(coal,(x,0,1.29),(.04,12,.58))
        flag.visible_camera=False
        flag.visible_shadow=False
    cam=bpy.data.cameras.new('c')
    co=bpy.data.objects.new('c',cam)
    scene.collection.objects.link(co)
    scene.camera=co
    return co,cam,None
