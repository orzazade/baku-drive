"""Reimport the deliverables before each street study. Scale figures are preview-only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
folder=root/'views'
folder.mkdir(exist_ok=True)

def study(obj):
    name=obj.name
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=5
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3
    scene.render.resolution_percentage=100
    scene.render.resolution_x=640
    scene.render.resolution_y=440
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=92
    scene.world=bpy.data.worlds.new('Bay')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value=(.57,.74,.97,1)
    bg.inputs[1].default_value=.60
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.object.light_add(type='SUN')
    sun=bpy.context.object
    sun.data.energy=4.6
    sun.data.angle=.12
    sun.data.color=(1,.83,.64)
    sun.rotation_euler=Vector((.82,.4,-.94)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    cam.data.clip_end=1200
    scene.camera=cam
    low,high=map(Vector,zip(*[(min(v),max(v)) for v in zip(*obj.bound_box)]))
    boat=name in ['Boat','Barge']
    quay=name in ['SeaWall','SeaSteps']
    ground=-3.53 if name=='SeaWall' else -1.83 if name=='SeaSteps' else -.025
    if name=='FunicularTrack':ground=-.34
    if name=='YachtClub':
        ground=4
        boat=True
    mat=bpy.data.materials.new('Stage')
    mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.052,.167,.231,1) if boat else (.32,.29,.237,1)
    bpy.ops.mesh.primitive_plane_add(size=500,location=(0,0,ground))
    bpy.context.object.data.materials.append(mat)
    if name=='LittleVenice':
        # A preview-only water plane below the coping and raised islands for context.
        import placement as osm
        cx,cy=osm.centre(356483868)
        water=bpy.data.materials.new('PreviewWater')
        water.use_nodes=True
        water.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.046,.211,.248,1)
        shores=Object()
        relation=next(e for e in osm.entries if e['type']=='relation' and e['id']==5320705)
        for member in relation['members']:
            outer=member['role']=='outer'
            contour=[(x-cx,y-cy,-.012 if outer else .017) for x,y in osm.points(member['ref'])[:-1]]
            area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(contour,contour[1:]+contour[:1]))
            shores.face(water if outer else mat,*contour[::1 if area>0 else -1])
        scene.collection.objects.link(bpy.data.objects.new('Context',shores.finish('Context')))
    man=Model()
    k='Scale'
    man.profile(k,0,0,[(.813,.132),(1.01,.141),(1.37,.188),(1.465,.071)],10)
    man.profile(k,0,0,[(1.443,.064),(1.518,.068),(1.58,.11),(1.687,.10),(1.75,.046)],12)
    for s in sides:
        man.rod(k,(s*.083,0,.88),(s*.127,0,.44),.087,9,.069)
        man.rod(k,(s*.127,0,.44),(s*.138,0,.061),.069,9,.04)
        man.box(k,s*.138,-.055,0,.106,.22,.077)
        man.rod(k,(s*.155,0,1.361),(s*.255,-.048,.815),.064,9,.038)
    mk=bpy.data.materials.new(k)
    mk.use_nodes=True
    mk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.075,.083,.10,1)
    man.colors=[mk]*len(man.faces)
    person=bpy.data.objects.new(k,man.finish('Scale'))
    scene.collection.objects.link(person)
    person.location=(low.x-.44,low.y+.08,0)
    if boat:person.location=(0,2.5,.81) if name=='Boat' else (3.8,6,2.15)
    if name=='YachtClub':person.location=(-4,-14,5.4)
    if quay:person.location=(low.x+.31,.19,0)
    if name=='SeaSteps':person.location=(2.4,0,0)
    if name=='SeaRail':
        for x in [-2,2]:
            copy=obj.copy()
            scene.collection.objects.link(copy)
            copy.location.x=x
        person.location=(-1.5,-.5,0)
    if name=='SeaWall':
        for x in [-4,4]:
            copy=obj.copy()
            scene.collection.objects.link(copy)
            copy.location.x=x
    span=max(obj.dimensions)
    centre=(low+high)*.5
    for shot in ['4','15','full']:
        if shot=='full':
            # A third view fits long and tall landmarks at a useful distance.
            aim=centre.copy()
            if span<5:aim.x-=.22
            aim.z=max(.69,aim.z) if not quay else aim.z
            if name=='SeaWall':aim.z=-.66
            if boat:direction=Vector((1,-.57,.43))
            elif name=='LittleVenice':direction=Vector((1,-.41,1.17))
            else:direction=Vector((.46,-1,.28 if span>5 else .38))
            cam.location=aim+direction.normalized()*max(4.65,span*1.82)
            cam.data.lens=37 if obj.dimensions.z>span*.86 else 43
            if name=='SeaWall':cam.data.lens=31
        else:
            dist=float(shot)
            x=centre.x if span<10 else 0
            if name=='FunicularUpper':x=3.56
            if name=='LittleVenice':
                x=11
                low.y=-38
                person.location=(x-1.35,low.y-.41,0)
            if name=='YachtClub':
                low.y=-15
                x=-4
            cam.location=(x+.23*dist,low.y-dist,6.8 if name=='YachtClub' else 1.4)
            aim=Vector((x,low.y+.12,min(high.z*.43,1.35+.29*dist)))
            if name=='FunicularTrack':aim.z=-.1
            if quay:aim.z=-.7
            if name=='YachtClub':aim.z+=5.4
            cam.data.lens=32
            if name=='BahramGur':cam.data.lens=26
            if name=='SeaWall':cam.data.lens=24
            if span>10 and not boat and name!='LittleVenice':person.location=(x-1.52,low.y-.37,0)
        cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(folder/f'{name}-{shot}.jpg')
        bpy.ops.render.render(write_still=True)

for path in sorted(root.glob('*.glb')):
    if args and path.stem not in args and path.stem!='Shore':continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    items=list(bpy.context.selected_objects)
    for obj in items:obj.hide_render=True
    for obj in items:
        if args and obj.name not in args and path.stem not in args:continue
        obj.hide_render=False
        study(obj)
        obj.hide_render=True
        for extra in list(bpy.context.scene.objects):
            if extra not in items:bpy.data.objects.remove(extra,do_unlink=True)
