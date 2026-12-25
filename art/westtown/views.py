"""Pictures of the estate from its models and places.json: blender -b -t 4 --factory-startup -P views.py -- <shot> ...
A shot stands in the estate's own grid (sites.py): eye u, v, height, then yaw, pitch, roll in degrees and lens / picture width."""
import bpy, json, sys
from math import *
from pathlib import Path
from mathutils import Matrix, Vector
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import sites

def look(u, v, h, tu, tv, th, lens):
    dx, dy, dz = tu - u, -(tv - v), th - h
    return u, v, h, degrees(atan2(dy, dx)), degrees(atan2(dz, hypot(dx, dy))), 0, lens
shots = {
    'Air': ((356.5, 98.6, 159.2, 162.2, -23.9, -1.38, 1.188), (1280, 853)),           # as the drone picture of the builder's site
    'Air4': ((695.9, -680.9, 315.6, 226.3, -16.4, -2.41, 2.625), (1500, 882)),           # as the builder's drawing from the air
    'Road': ((-277.9, 35.7, 1.7, 23.7, 13.5, -1.27, .552), (1280, 960)),                # as the photo from the metro square
    'Gate': (look(196, 32, 1.6, 120, 22, 14, .75), (1280, 800)),
    'Yard': (look(84, -30, 1.6, 40, -74, 20, .62), (1000, 1200)),
    'School': (look(84, 18, 1.7, 63, 44, 7, .62), (1280, 853)),
    'Plan': ((20, -8, 620, 90, -89.9, 0, 1.45), (1500, 1000)),
    'Entrance': (look(63, -86, 1.7, 47, -73, 5, .62), (1100, 900)),
    'YardFromAbove': (look(82.5, -84, 45, 44, -88, 17, .56), (1200, 900)),               # as the photo from a balcony
    'TowerFoot': (look(-60, 98, 1.7, -38, 74, 8, .7), (1100, 900)),
}
want = sys.argv[sys.argv.index('--') + 1:] or list(shots)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
meshes = {}
def model(name):
    if name not in meshes:
        bpy.ops.import_scene.gltf(filepath=str(here/(name + '.glb')))
        o = [q for q in bpy.context.selected_objects if q.type == 'MESH'][0]
        me = o.data.copy(); me.transform(o.matrix_world); meshes[name] = me
        for q in list(bpy.context.selected_objects): bpy.data.objects.remove(q)
    return meshes[name]
def put(item):
    x, y = (item['lon'] - 49.8425)*sites.KX, (item['lat'] - 40.37)*sites.KY
    u, v = sites.grid(x, y)
    a = radians(180 - item['turn'] - sites.GRID)            # own +X against the grid, seen with x = u, y = -v
    o = bpy.data.objects.new(item.get('name', 'thing'), model(item['model'])); sc.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((u, -v, item.get('up', 0))) @ Matrix.Rotation(a, 4, 'Z')
for item in json.loads((here/'places.json').read_text()): put(item)
def paint(name, c, rough=.9):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; b = mat.node_tree.nodes['Principled BSDF']
    b.inputs[0].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; return mat
bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.03)); bpy.context.object.data.materials.append(paint('ground', (.12, .115, .105)))
if (here/'things.json').exists():
    t = json.loads((here/'things.json').read_text())
    for item in t.get('models', []): put(item)
    tone = dict(lawn=(.10, .17, .05), paving=(.30, .28, .25), parking=(.09, .09, .095), playground=(.25, .07, .05), sport=(.06, .16, .07), asphalt=(.06, .06, .065))
    for n, area in enumerate(t.get('areas', [])):
        q = [sites.grid((b - 49.8425)*sites.KX, (a - 40.37)*sites.KY) for a, b in area['outline']]
        me = bpy.data.meshes.new('area'); me.from_pydata([(u, -v, .001*n - .02) for u, v in q], [], [list(range(len(q)))]); me.materials.append(paint(area['kind'], tone[area['kind']]))
        sc.collection.objects.link(bpy.data.objects.new('area', me))
    bark, leaf, metal = paint('bark', (.12, .08, .05)), paint('leaf', (.045, .085, .03)), paint('metal', (.03, .03, .035))
    def at(e): return sites.grid((e['lon'] - 49.8425)*sites.KX, (e['lat'] - 40.37)*sites.KY)
    for e in t.get('trees', []):
        u, v = at(e); k = e['kind']; h = e.get('height_m', 5)
        if k == 'bush': bpy.ops.mesh.primitive_ico_sphere_add(radius=.55, location=(u, -v, .9 if e.get('raised') else .45))
        elif k == 'cypress': bpy.ops.mesh.primitive_cone_add(radius1=h*.17, depth=h, vertices=9, location=(u, -v, h/2 + .4))
        else: bpy.ops.mesh.primitive_ico_sphere_add(radius=h*.3, location=(u, -v, h*.75))
        bpy.context.object.data.materials.append(leaf)
    for e in t['lamps'] + t['benches']: put(dict(e, model=e['kind']))
    arm = paint('arm', (.8, .75, .7)); post = paint('post', (.8, .35, .02))
    for e in t.get('barriers', []):
        u, v = at(e); a = radians(e['drive_deg'] - sites.GRID); s = -1 if e['post_side'] == 'right' else 1
        d = Vector((-sin(a), cos(a), 0))*s; c = Vector((u, -v, 0)); L = e['arm_m']
        o = c + d*(L/2 + .2); bpy.ops.mesh.primitive_cube_add(size=1, location=o + Vector((0, 0, .55))); bpy.context.object.scale = (.35, .3, 1.1); bpy.context.object.data.materials.append(post)
        bpy.ops.mesh.primitive_cube_add(size=1, location=c + Vector((0, 0, .95)), rotation=(0, 0, atan2(d.y, d.x))); bpy.context.object.scale = (L, .06, .1); bpy.context.object.data.materials.append(arm)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.render.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.world = bpy.data.worlds.new('Sky'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.52, .66, .9, 1)
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.color = (1, .93, .82); sun.data.angle = .01
bearing = radians(-109 - sites.GRID + 34); sun.rotation_euler = Vector((cos(bearing)*.76, sin(bearing)*.76, .65)).to_track_quat('Z', 'Y').to_euler()
cam = sc.camera = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye')); sc.collection.objects.link(cam); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_end = 3000
out = here/'views'; out.mkdir(exist_ok=True)
for name in want:
    (u, v, h, yaw, pit, rol, f), (w, d) = shots[name]
    y, p, r = map(radians, (yaw, pit, rol))
    fw = Vector((cos(y)*cos(p), sin(y)*cos(p), sin(p))); rt = Vector((sin(y), -cos(y), 0)); up = rt.cross(fw)
    a, b = cos(r)*rt + sin(r)*up, -sin(r)*rt + cos(r)*up
    cam.matrix_world = Matrix.Translation((u, -v, h)) @ Matrix((a, b, -fw)).transposed().to_4x4()
    cam.data.lens = f*cam.data.sensor_width
    sc.render.resolution_x, sc.render.resolution_y = w, d; sc.render.filepath = str(out/(name + '.jpg')); bpy.ops.render.render(write_still=True)
    print('VIEW', name, flush=True)
