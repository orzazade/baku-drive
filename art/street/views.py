"""Render the actual GLB in side light. Same lens within each pair."""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from geometry import Piece
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'Street.glb'))
scene=bpy.context.scene
objects={o.name:o for o in scene.objects}
for o in objects.values():o.hide_render=True
def plain(name,col):
    m=bpy.data.materials.new(name)
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1)
    return m
person=Piece('Scale')
for s in [-1,1]:
    person.tube('ffffff',(s*.083,0,.91),(s*.12,0,.076),.087,10,.049)
    person.box('ffffff',s*.12,-.04,0,.122,.249,.095,r=.026)
    person.tube('ffffff',(s*.195,0,1.39),(s*.269,-.05,.799),.057,10,.036)
person.post('ffffff',0,0,[(.8,.142),(.94,.192),(1.15,.155),(1.34,.219),(1.425,.205),(1.487,.079),(1.524,.074),(1.593,.118),(1.697,.104),(1.75,.043)])
# Scale figure is a neutral silhouette in the preview only.
mesh=bpy.data.meshes.new('Scale')
mesh.from_pydata(person.verts,[],person.faces)
mesh.materials.append(plain('Scale',(.119,.143,.166)))
human=bpy.data.objects.new('Scale',mesh)
scene.collection.objects.link(human)
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.001))
ground=bpy.context.object
ground.data.materials.append(plain('Ground',(.31,.292,.265)))
# Cut the stair opening out of the preview pavement.
paving=[]
cobble=plain('Basalt',(.089,.084,.081))
ivory=plain('Travertine',(.64,.615,.542))
for x,y,w,d in [(-26.25,0,47.5,100),(26.25,0,47.5,100),(0,-27.2,5,45.6),(0,27.75,5,44.5)]:
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,-.001))
    slab=bpy.context.object
    slab.scale=(w,d,1)
    slab.data.materials.append(cobble)
    paving.append(slab)
# Sahil pavement is context only, outside the geometry handed to the map.
fans=Piece('Fans')
for row in range(-9,7):
    for col in range(-6,7):
        x,y=col*2.68+row%2*1.34,1.32*row
        if abs(x)<4.3 and -6.3<y<7.4:continue
        for j in range(24):
            def edge(k,r):return (x+r*math.cos(k*math.pi/24),y-r*math.sin(k*math.pi/24),.001)
            fans.face([edge(j,1.29),edge(j+1,1.29),edge(j+1,1.336),edge(j,1.336)],'ffffff')
fanmesh=bpy.data.meshes.new('Fans')
fanmesh.from_pydata(fans.verts,[],fans.faces)
fanmesh.materials.append(ivory)
fanobj=bpy.data.objects.new('Fans',fanmesh)
scene.collection.objects.link(fanobj)
paving.append(fanobj)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,1,4))
wall=bpy.context.object
wall.dimensions=(40,2,14)
wall.data.materials.append(plain('Limestone',(.59,.462,.324)))
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object
sun.data.energy=3.1
sun.data.angle=.09
sun.data.color=(1,.86,.7)
sun.rotation_euler=Vector((.83,.45,-.93)).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Sky')
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.62,.77,.99,1)
bpy.ops.object.camera_add()
cam=scene.camera=bpy.context.object
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
scene.render.use_persistent_data=True
scene.render.resolution_x=scene.render.resolution_y=520
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=96
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
data=json.loads((root/'street.json').read_text())
for name,row in data.items():
    if '--' in sys.argv and name not in sys.argv[sys.argv.index('--')+1:]: continue
    ground.hide_render=name=='MetroArch'
    for slab in paving:slab.hide_render=not ground.hide_render
    wall.hide_render=name not in ('LampWall','MetroSign')
    o=objects[name]
    o.hide_render=False
    low,high=row['bounds']
    human.location=(high[0]+.49,0,0)
    if not wall.hide_render:human.location.y=-.32
    if name=='MetroArch':human.location.y=-5.45
    if name=='BusStop':human.location.x+=.31
    center=(low[0]+human.location.x+.23)/2
    height=max(1.75,high[2])
    angle=.23 if name.startswith('Sign') else .39
    if name.startswith(('Lamp','Pole')):angle=.95
    if name=='MetroArch':angle=.45
    if name=='BusStop':angle=.81
    if name=='Billboard':angle=.1
    if name.startswith('LightArm'):angle=.07
    y=low[1] if name=='MetroArch' else 0
    for dist in [4,15]:
        cam.location=(center+dist*math.sin(angle),y-dist*math.cos(angle),1.4)
        if dist==4:
            # Fit the near frame to the projection, including tall poles and outstretched arms.
            pts=[Vector(v.co) for v in o.data.vertices if v.co.z>=-.01]+[human.location+v.co for v in mesh.vertices]
            pitches=[math.atan2(p.z-1.4,(p.x-center)*-math.sin(angle)+(p.y-y)*math.cos(angle)+4) for p in pts]
            elev=(max(pitches)+min(pitches))/2
            direction=Vector((-math.sin(angle)*math.cos(elev),math.cos(angle)*math.cos(elev),math.sin(elev)))
            rot=direction.to_track_quat('-Z','Y')
            rel=[rot.inverted()@(p-cam.location) for p in pts]
            extent=max(max(abs(p.x),abs(p.y))/-p.z for p in rel)
            cam.data.lens=15.4/extent
        else:rot=(Vector((center,y,height/2))-cam.location).to_track_quat('-Z','Y')
        cam.rotation_euler=rot.to_euler()
        scene.render.filepath=str(root/'target'/f'{name}{dist}.jpg')
        bpy.ops.render.render(write_still=True)
    if name=='MetroArch':
        human.hide_render=True
        cam.location=(1.24,-6.95,3.53)
        cam.rotation_euler=(Vector((0,-2.22,-.25))-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=19
        scene.render.filepath=str(root/'views'/'Steps.jpg')
        bpy.ops.render.render(write_still=True)
        human.hide_render=False
    if name in ('LampTwin','LightPost','LampOne','SignDirections','Kiosk','ManholeLid','FenceIron'):
        target,location,lens={
            'LampTwin':((0,0,8.71),(3.6,-1.76,7.3),57),
            'LampOne':((0,0,1.48),(1.08,-2.81,1.4),36),
            'LightPost':((0,-.11,3.79),(1.37,-3.2,2.3),88),
            'SignDirections':((0,-.04,4.5),(.8,-4.4,3.86),44),
            'ManholeLid':((0,0,.005),(.64,-.79,1.4),58),
            'Kiosk':((0,0,1.95),(2.37,-5.9,2.97),41),
            'FenceIron':((0,0,.61),(1.44,-4.85,1.4),39),
        }[name]
        human.hide_render=True
        copies=[]
        if name=='FenceIron':
            for x in [-2,2]:
                copy=o.copy()
                scene.collection.objects.link(copy)
                copy.location.x=x
                copies.append(copy)
        cam.location=location
        cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        scene.render.filepath=str(root/'target'/f'{name}Detail.jpg')
        bpy.ops.render.render(write_still=True)
        for copy in copies:copy.hide_render=True
        human.hide_render=False
    o.hide_render=True
print('Rendered near and far views')
