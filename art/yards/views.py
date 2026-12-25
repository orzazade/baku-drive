"""Pictures of the pieces beside a person of 1.75 m, from 1.4 m above the ground, near and at 15 m, and one yard put together. Names after `--` render only those."""
from math import radians
from pathlib import Path
import sys
import bpy
from mathutils import Vector
root = Path(__file__).resolve().parent
only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / 'Yards.glb'))
kit = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
for o in kit.values(): o.hide_render = True
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.render.use_persistent_data = True
S.render.image_settings.file_format = 'JPEG'; S.view_settings.view_transform = 'AgX'
world = S.world = bpy.data.worlds.new('sky'); world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.42, .60, .85, 1); world.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.6; sun.data.angle = .01; sun.rotation_euler = (radians(50), 0, radians(-42)); S.collection.objects.link(sun)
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


def put(name, x, y, turn=0):
    o = kit[name].copy(); o.hide_render = False; o.location = (x, y, 0); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, radians(turn)); S.collection.objects.link(o); made.append(o)


def person(x, y): box((x - .2, y - .12, 0), (x + .2, y + .12, 1.5), plain('coat', (.25, .06, .05))); box((x - .1, y - .1, 1.5), (x + .1, y + .1, 1.75), plain('skin', (.5, .3, .2)))


def shot(name, eye, at, lens, size=(1500, 850)):
    if not only or name in only:
        S.render.resolution_x, S.render.resolution_y = size; cam.location = eye; cam.data.lens = lens
        cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        S.render.filepath = str(root / 'views' / f'{name}.jpg'); S.render.image_settings.quality = 88; bpy.ops.render.render(write_still=True); print('VIEW', name)


def clear():
    for o in made: bpy.data.objects.remove(o)
    made.clear()


def ground(): box((-90, -60, -.05), (90, 90, 0), plain('ground', (.20, .18, .15)))


ground()
for i, k in enumerate('ABCBA'): put('YardGarage' + k, i * 3.3, 0)
person(5, -3.6)
shot('Garages', (3.3, -7.6, 1.4), (4.2, 0, 1.2), 24); shot('GaragesFar', (-6, -16, 1.4), (6, 0, 1.2), 34); shot('GaragesRoof', (-7, -9, 6), (5, 0, 1.4), 28)
clear(); ground(); put('YardLine', 0, 0); put('YardLineEmpty', 6, 0); person(-3, -.6)
shot('Washing', (-.4, -4.6, 1.4), (.3, 0, 1.2), 24); shot('WashingFar', (4, -15, 1.4), (3, 0, 1.2), 45)
clear(); ground(); put('YardSwing', -4.2, 0); put('YardSlide', 0, 0, 40); put('YardClimber', 3.6, 0, 25); put('YardSand', .4, -2.8, 10); person(-1.9, -.4)
shot('Play', (0, -7.4, 1.4), (-.1, 0, .9), 24); shot('PlayFar', (5, -15, 1.4), (0, 0, .8), 45)
clear(); ground(); put('YardGazebo', 0, 0, 15); put('YardBench', 3.4, -.4); put('YardBeater', 3.4, 1.6); put('YardWoodpile', -4.2, .5, 12); person(1.9, -.8)
shot('Sit', (.2, -5, 1.4), (.3, 0, 1.1), 22); shot('SitFar', (-5, -15, 1.4), (0, 0, 1), 42); shot('Table', (.9, -2.1, 1.7), (0, 0, .75), 28)
clear(); ground(); [put('YardFenceLow', x, 0) for x in (-3, -1, 1, 3)]; [put('YardTyre', -3.4 + .8 * k, -1.1) for k in range(6)]; person(2.6, -.8)
shot('Fence', (-1.2, -4, 1.4), (-.6, 0, .3), 26)
clear(); ground(); [put('GasPipeRun', x, 0) for x in (-8.5, -4.5, 4.5, 8.5)]; put('GasPipeGate', 0, 0); box((-10.5, .3, 0), (-2.1, .5, 2.2), plain('wall', (.45, .38, .27))); box((2.1, .3, 0), (10.5, .5, 2.2), plain('wall', (.45, .38, .27))); person(1, -.4)
shot('Gas', (-3, -9, 1.4), (-.4, 0, 2.1), 24)
clear(); ground(); put('YardTransformer', 0, 0); put('YardTransformer', 6.5, 0, -90); person(2.4, -2.2)
shot('House', (1.2, -8, 1.4), (2.4, 0, 1.6), 24)
clear(); ground()
for i, k in enumerate('CABCABB'): put('YardGarage' + k, -11 + i * 3.3, 14)
for x in range(-13, 13, 4): put('GasPipeRun', x, 10.6)
put('YardLine', -5.6, 5.2, 8); put('YardSwing', 1.2, 4.6, -12); put('YardSlide', 4.6, 6.4, 25); put('YardClimber', 7.6, 3.4, 30); put('YardSand', 3.6, 1.9, 8); put('YardGazebo', -3.4, .6, 12); put('YardBench', -.6, .4, -10); put('YardBeater', -8.4, 1.6, 35)
put('YardTransformer', 12.4, 8, -25); put('YardWoodpile', 8.6, .2, 25)
for k in range(5): put('YardFenceLow', -8 + 2 * k, -2.2)
for k in range(6): put('YardTyre', 3 + .85 * k, -2.0)
person(.8, 1.7); person(-5.4, 3.6)
shot('Yard', (1.5, -10.5, 3.2), (.4, 6, 1.0), 24, (2000, 1000))
