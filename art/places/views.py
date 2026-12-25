"""Three cameras for each imported GLB. Distances referenced to the entrance plane."""
import sys,json,bpy
from pathlib import Path
from mathutils import Vector
from math import radians
root=Path(__file__).resolve().parent
out=root/'views'
out.mkdir(exist_ok=True)
# Door x, door y, pavement beyond door
doors={'Ismailiyya':(0,-28.32,1.5),'CityHall':(1,-32,2),'Philharmonic':(2.7,-27.7,1.8),
       'NizamiMuseum':(0,-22.5,2),'OperaTheatre':(0,-29.38,2.6),'DramaTheatre':(1.97,-38.32,2.7),
       'ShirvanshahPalace':(-16.9,-22.1,1.6),'MuhammadMosque':(-2,-3.7,1),
       'JumaMosque':(0,-10.2,1.5),'SabunchuStation':(0,-7.39,2.03),
       'StationHall':(17.78,-26.67,2.13),'TazaPirMosque':(0,-14.77,1.61),'GuliyevHouse':(4.4,-9.2,1.6)}
chosen=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for item in json.loads((root/'places.json').read_text()):
    name=item['name']
    if chosen and name not in chosen:continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root/(name+'.glb')))
    obj,=bpy.context.selected_objects
    w,d,h=obj.dimensions
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=4
    s.cycles.use_denoising=True
    s.cycles.max_bounces=2
    s.render.resolution_x=900
    s.render.resolution_y=600
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.quality=92
    s.world=bpy.data.worlds.new('Sky')
    s.world.use_nodes=True
    s.world.node_tree.nodes["Background"].inputs[0].default_value=(.63,.8,1,1)
    s.view_settings.exposure=.15
    bpy.ops.object.light_add(type='SUN')
    sun=bpy.context.object
    sun.data.energy=5
    sun.data.angle=.085
    sun.data.color=(1,.89,.74)
    sun.rotation_euler=Vector((.83,.69,-.92)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=2500,location=(0,0,-.015))
    ground=bpy.data.materials.new('Paving')
    ground.use_nodes=True
    ground.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.23,.215,.19,1)
    bpy.context.object.data.materials.append(ground)
    x,y,g=doors[name]
    person=1.12 if name in ('OperaTheatre','DramaTheatre') else 2.04 if name in ('StationHall','TazaPirMosque') else 2.21
    ink=bpy.data.materials.new('Scale')
    ink.use_nodes=True
    ink.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.065,.085,.105,1)
    for u,z,a,b in [(0,1.625,.113,.125),(0,1.155,.194,.371),
                    (-.102,.46,.089,.46),(.102,.46,.089,.46),(-.208,1.14,.056,.327),(.208,1.14,.056,.327)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=(x+person+u,y-g,z))
        bpy.context.object.scale=(a,a*.83,b)
        bpy.context.object.data.materials.append(ink)
    bpy.ops.object.camera_add()
    cam=s.camera=bpy.context.object
    cam.data.clip_end=1800
    def shoot(label,pos,focus,lens):
        cam.location=pos
        cam.rotation_euler=(Vector(focus)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        s.render.filepath=str(out/(name+label+'.jpg'))
        bpy.ops.render.render(write_still=True)
    shoot('Near',(x-1.3,y-4,1.4),(x+.32,y,2.45),17)
    shoot('Street',(x+4,y-15,1.4),(x,y,6.2),16)
    r=max(w,h*1.62)
    shoot('',(-.22*w,y-1.24*r,h*.24),(0,y+d*.13,h*.47),36)
    print('VIEWS',name,flush=True)
