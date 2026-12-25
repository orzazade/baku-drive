"""Pictures of the pieces: the lamps beside a person of 1.75 m, the rails and walls close by, and three stretches of road put together as the map maker does."""
from math import radians
from pathlib import Path
import sys
import bpy
from mathutils import Vector
root = Path(__file__).resolve().parent
only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / 'BigRoads.glb'))
kit = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
for o in kit.values(): o.hide_render = True
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True
S.render.image_settings.file_format = 'JPEG'; S.view_settings.view_transform = 'AgX'
world = S.world = bpy.data.worlds.new('sky'); world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.42, .60, .85, 1); world.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.6; sun.data.angle = .01; sun.rotation_euler = (radians(48), 0, radians(40)); S.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam
made = []

def plain(name, colour):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*colour, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9
    return m

def box(lo, hi, m):
    v = [(x, y, z) for z in (lo[2], hi[2]) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]
    me = bpy.data.meshes.new('b'); me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(m)
    o = bpy.data.objects.new('b', me); S.collection.objects.link(o); made.append(o)

def put(name, x, y, turn=0, size=(1, 1, 1), z=0):
    o = kit[name].copy(); o.hide_render = False; o.location = (x, y, z); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, radians(turn)); o.scale = size
    S.collection.objects.link(o); made.append(o)

def person(x, y): box((x - .2, y - .12, 0), (x + .2, y + .12, 1.5), plain('coat', (.25, .06, .05))); box((x - .1, y - .1, 1.5), (x + .1, y + .1, 1.75), plain('skin', (.5, .3, .2)))

def shot(name, eye, at, lens, size=(1500, 850)):
    S.render.resolution_x, S.render.resolution_y = size; cam.location = eye; cam.data.lens = lens
    cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    S.render.filepath = str(root / 'views' / f'{name}.jpg'); S.render.image_settings.quality = 88; bpy.ops.render.render(write_still=True)
    for o in made: bpy.data.objects.remove(o)
    made.clear(); print('VIEW', name)

ASPHALT, WHITE, YELLOW, EARTH, KERB = plain('asphalt', (.045, .045, .048)), plain('white', (.72, .72, .68)), plain('yellow', (.62, .36, .03)), plain('earth', (.27, .21, .14)), plain('kerb', (.36, .34, .30))

def lamps():
    box((-30, -30, -.05), (60, 60, 0), EARTH)
    for i, k in enumerate(['LampRoadOne', 'LampRoadTwo', 'LampRoadTee', 'LampRoadFour']): put(k, i * 5, 0, -65)
    person(-1.4, -.5)
    shot('Lamps', (7.5, -26, 1.7), (7.5, 0, 5.6), 34, (1500, 1100))

def close():
    box((-30, -30, -.05), (60, 60, 0), EARTH)
    put('CrashRailEndB', -2, 0); [put('CrashRail', x, 0) for x in (0, 4)]; put('CrashRailEndA', 6, 0)
    put('CrashWallEnd', 10, 0, 180); [put('CrashWall', x, 0) for x in (12, 16)]; put('CrashWallEnd', 18, 0)
    for x in (24, 28): put('MedianWall', x, 0); put('MedianPaved', x, -.05); put('MedianWall', x, 4, 180); put('MedianPaved', x, 4.05, 180)
    person(8.2, .4)
    shot('Close', (11, -15, 3.6), (12.6, 0, .4), 27, (2000, 800))

def road(name, gap, fill, lamp, side, extra=None):
    box((-60, -40, -.05), (300, 45, 0), EARTH)
    half = gap / 2
    for s in (-1, 1):
        a, b = sorted((s * half, s * (half + 11))); box((-60, a, 0), (300, b, .01), ASPHALT)
        for k in range(-4, 24):
            for lane in (3.6, 7.2): c = s * (half + lane); box((k * 10, c - .07, .01), (k * 10 + 3, c + .07, .014), WHITE)
        c = s * (half + .32); box((-60, c - .08, .01), (300, c + .08, .014), YELLOW)
        for x in range(-58, 300, 4): fill(x, s, half)
        for x in range(-40, 300, 45):
            if side: put(side, x, s * (half + 11.6), 0 if s > 0 else 180)
    for x in range(-40, 300, 40 if lamp != 'LampRoadFour' else 32):
        if lamp: put(lamp, x, 0, z=.59 if extra else 0)
    shot(name, (-30, -(half + 5.4), 1.9), (30, -(half + 3.2), 2.9), 24)

def rail(x, s, half): put('CrashRail', x, s * (half - .5), 0 if s < 0 else 180)
def wall(x, s, half): put('CrashWall', x, s * (half - .45))
def filled(top):
    def f(x, s, half): put('MedianWall', x, s * (half - .45), 0 if s < 0 else 180); put(top, x, s * (half - .38), 0 if s < 0 else 180, (1, (half - .38) / 2, 1))
    return f
todo = {'Lamps': lamps, 'Close': close, 'Ring': lambda: road('Ring', 5, rail, None, 'LampRoadOne'), 'RingTee': lambda: road('RingTee', 7, rail, 'LampRoadTee', None),
        'Moscow': lambda: road('Moscow', 5, filled('MedianPaved'), 'LampRoadFour', None, True), 'Sumqayit': lambda: road('Sumqayit', 3.4, wall, None, 'LampRoadOne')}
for k, f in todo.items():
    if not only or k in only: f()
