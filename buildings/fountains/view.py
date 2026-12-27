"""Test pictures, several in one go, with a stand-in for the game's water.
nice blender -b --factory-startup -P fountains/view.py -- <Fountains.glb> <folder> [shots=Name,Name] [samples=64] [set=1]
Shots: SHOTS below, each beside its photo. set=1: the general pieces in rows."""
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
from mathutils import Vector, Matrix, noise
import glb
#         piece: (eye, to, width of the view in degrees, sun from (degrees, 0 = from the camera's right, 90 = from behind the camera), width, height, wall of green behind, extra pieces (name, x, y, turn))
SHOTS = {
 'MushroomFountain': ((0, -13.5, 1.9), (0, 0, 1.75), 52, 60, 960, 628, 16, [('SquareColonnade', 0, 0, 0)]),
 'BallsFountain': ((-3.6, -10.2, 1.7), (.3, 0, 1.75), 52, 40, 960, 638, 14, []),
 'StepFountain': ((.5, -14.5, 2.6), (0, 0, .8), 50, 60, 960, 640, 16, []),
 'SunkBasinWide': ((-4.6, -9.5, 1.7), (.3, 0, -.2), 48, 20, 960, 720, 14, [('SunkBasinNarrow', 6.2, 1, 0)]),
 'TierFountain': ((0, -17, 1.6), (0, 0, 2.5), 52, 200, 960, 631, 16, []),
 'GarlandFountain': ((-.6, -7.6, 1.65), (0, 0, 1.6), 58, 30, 960, 720, 11, []),
 'PagodaFountain': ((3.0, -8.2, 1.9), (1.6, 0, 1.9), 50, 40, 720, 960, 0, [('PagodaFountain', 5, 27, 0)]),
 'WhiteBowlsFountain': ((0, -14.5, 1.7), (0, 0, 1.4), 54, 70, 960, 640, 14, []),
 'DandelionFountain': ((9.6, -7.0, 2.1), (0, .4, 1.1), 56, 90, 960, 638, 16, []),
 'SwansFountain': ((-1, -10.5, 1.8), (0, 0, 1.2), 62, 90, 960, 540, 16, []),
 'MusicFountain': ((-5, -17.5, 1.7), (6.5, 0, 3.6), 66, 150, 960, 720, 40, []),
 'SevenBeautiesFountain': ((0, -21, 1.7), (0, 0, 3.4), 56, 60, 960, 640, 30, []),
 'KhaganiFountain': ((-10.5, -9.5, 1.7), (1.5, 0, .6), 58, 60, 960, 640, 14, []),
 'PalacePool': ((0, -4.2, 1.6), (0, 0, .1), 50, 60, 960, 640, 6, []),
 'GlobeFountain': ((-2, -31, 1.7), (0, 0, 2.6), 62, 60, 960, 560, 40, []),
 'MarblePool': ((-28.5, -5.2, 1.7), (0, 1.2, .2), 58, 60, 720, 960, 30, []),
 'PhilharmonicFountain': ((-1.6, -10.4, 2.6), (.2, 0, 2.5), 60, 60, 960, 700, 15, []),
 'GateFountain': ((0, -10.4, 2.3), (0, 0, 1.5), 62, 60, 960, 616, 14, []), 'OldCityWell': ((.1, -3.9, 1.55), (0, -.2, .75), 42, 60, 720, 960, 3, []), 'ParkLake': ((-20, -34, 1.7), (0, 0, 2.5), 66, 60, 1200, 640, 60, []),
 'PhilharmonicBoy': ((-5.3, -5.6, 1.5), (-1.6, -3.85, 1.2), 26, 60, 720, 960, 15, []),
 'WallFountain': ((.35, -5.2, 1.6), (0, 0, 1.3), 48, 60, 960, 640, 4, []), 'DrinkingFountain': ((1.1, -2.0, 1.5), (0, -.1, .55), 48, 60, 720, 960, 6, []),
 'Rounds': ((9.5, -13, 4.6), (10.5, 6, .6), 74, 60, 1600, 900, 45, [(f'Round{d}{k}', x, y, 0) for d, y, xs in ((3, -3.4, (4.5, 9, 13.5)), (5, 3, (2.5, 10, 17.5)), (9, 13, (-1.5, 10.5, 22.5)), (15, 28.5, (-7.5, 11, 29.5))) for k, x in zip(('Jet', 'Ring', 'Crown'), xs)]),
 'Longs': ((-9.5, -9.0, 2.3), (2, 2.5, .4), 66, 60, 1600, 800, 30, [('LongEnd', -6, 0, 180), ('LongMid', -4, 0, 0), ('LongMid', 0, 0, 0), ('LongEnd', 2, 0, 0), ('LongWideEnd', -4, 10, 180), ('LongWideMid', -2, 10, 0), ('LongWideMid', 2, 10, 0), ('LongWideEnd', 4, 10, 0), ('DryJets', 10, 5, 10)]),
}
ALIAS = {'PhilharmonicBoy': 'PhilharmonicFountain', 'Rounds': None, 'Longs': None}


def water_like_the_game():
    im = bpy.data.images.load(os.path.join(HERE, 'textures', 'streaks.png')); im.colorspace_settings.name = 'Non-Color'
    for m in bpy.data.materials:
        if m.name not in ('Jet', 'Foam', 'Water'): continue
        n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
        if m.name == 'Water': b.inputs['Base Color'].default_value = (.045, .085, .075, 1); b.inputs['Roughness'].default_value = .04; b.inputs['Transmission Weight'].default_value = .55; b.inputs['IOR'].default_value = 1.33; continue
        n.clear(); out = n.new('ShaderNodeOutputMaterial'); mix = n.new('ShaderNodeMixShader'); clear = n.new('ShaderNodeBsdfTransparent'); d = n.new('ShaderNodeBsdfDiffuse'); t = n.new('ShaderNodeBsdfTranslucent'); w = n.new('ShaderNodeMixShader'); d.inputs[0].default_value = t.inputs[0].default_value = (.93, .95, .97, 1); w.inputs[0].default_value = .5
        uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; scale = n.new('ShaderNodeMapping'); scale.inputs['Scale'].default_value = (1, .8, 1) if m.name == 'Jet' else (1, .35, 1); tex = n.new('ShaderNodeTexImage'); tex.image = im; c = n.new('ShaderNodeVertexColor'); c.layer_name = 'Color'
        r = n.new('ShaderNodeMath'); r.operation = 'ADD'; e = n.new('ShaderNodeMapRange'); e.interpolation_type = 'SMOOTHSTEP'; e.inputs['From Min'].default_value = 1.; e.inputs['From Max'].default_value = 1.35 if m.name == 'Jet' else 1.7
        for p, q in ((uv.outputs[0], scale.inputs[0]), (scale.outputs[0], tex.inputs[0]), (tex.outputs[0], r.inputs[0]), (c.outputs[0], r.inputs[1]), (r.outputs[0], e.inputs[0]), (e.outputs[0], mix.inputs[0]), (d.outputs[0], w.inputs[1]), (t.outputs[0], w.inputs[2]), (clear.outputs[0], mix.inputs[1]), (w.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])): l.new(p, q)


def stuff(name, lo, hi, scale, rough=.9, brick=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8; c = n.new('ShaderNodeTexCoord'); r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*lo, 1); r.color_ramp.elements[1].color = (*hi, 1); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65; l.new(c.outputs['Object'], t.inputs[0]); l.new(t.outputs[0], r.inputs[0]); x = r.outputs[0]
    if brick: k = n.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = 1; k.inputs['Brick Width'].default_value, k.inputs['Row Height'].default_value = brick; k.inputs['Mortar Size'].default_value = .004; k.inputs['Color1'].default_value = (1, 1, 1, 1); k.inputs['Color2'].default_value = (.8, .8, .8, 1); k.inputs['Mortar'].default_value = (.4, .4, .4, 1); l.new(c.outputs['Object'], k.inputs[0]); q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; l.new(x, q.inputs[6]); l.new(k.outputs[0], q.inputs[7]); x = q.outputs[2]
    l.new(x, b.inputs[0]); return m


def main():
    a, o = glb.options(sys.argv); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.abspath(a[0])); home = {x.name: x for x in sc.objects if x.type == 'MESH'}
    for x in home.values(): x.hide_render = True
    water_like_the_game(); p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = int(o.get('samples', 64)); sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.render.use_persistent_data = False; sc.cycles.max_bounces = 6; sc.render.resolution_percentage = int(o.get("size", 75)); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes; sky = n.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; sky.sun_elevation = math.radians(38); w.node_tree.links.new(sky.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = .13
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 5.2; s.angle = .009; s.color = (1, .93, .82); sun = bpy.data.objects.new('sun', s); sc.collection.objects.link(sun); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    pave = stuff('pave', (.20, .195, .185), (.27, .26, .245), .6, brick=(.4, .2)); lawn = stuff('lawn', (.045, .085, .02), (.09, .14, .035), 3.); green = stuff('green', (.006, .014, .005), (.035, .06, .018), 1.4)
    bush = []
    for i in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1); q = bpy.context.object; me = q.data; r_ = random.Random(i)
        for v in me.vertices: v.co *= .86 + .30*noise.fractal(v.co*3 + Vector((i*7, 0, 0)), .7, 2.1, 5) + .10*r_.random()
        me.materials.append(green); bush.append(me); bpy.data.objects.remove(q)
    for name in (o['shots'].split(',') if 'shots' in o else list(SHOTS)):
        main_ = ALIAS.get(name, name)
        if main_ and main_ not in home: continue
        eye, to, wide, sa, W, H, wall, extra = SHOTS[name]; new = []
        for q in ([(main_, 0, 0, 0)] if main_ else []) + extra:
            if q[0] in home: c = home[q[0]].copy(); c.hide_render = False; c.matrix_world = Matrix.Translation((q[1], q[2], 0))@Matrix.Rotation(math.radians(q[3]), 4, 'Z')@home[q[0]].matrix_world; sc.collection.objects.link(c); new.append(c)
        V, F = [(-150, -150, 0), (150, -150, 0), (150, 150, 0), (-150, 150, 0)], [(0, 1, 2, 3)]
        me = bpy.data.meshes.new('g'); me.from_pydata(V, [], F); me.materials.append(lawn if name.startswith('Sunk') else pave); g = bpy.data.objects.new('g', me); sc.collection.objects.link(g); new.append(g)
        if wall:
            f = Vector(to) - Vector(eye); f.z = 0; f.normalize(); r = Vector((f.y, -f.x, 0)); m = Vector((0, 0, 0)) if main_ else Vector((10, 0, 0))
            for i in range(60):
                x = (i*.618 % 1 - .5)*wall*4; h = 3.2 + 3.5*(i*.377 % 1); q = bpy.data.objects.new('leaves', bush[i % 4]); q.location = m + f*(wall + 2.5*(i*.7548 % 1)) + r*x + Vector((0, 0, h*.62)); q.scale = (1.9 + wall*.03, 1.9 + wall*.03, h); q.rotation_euler.z = i*2.4; sc.collection.objects.link(q); new.append(q)
        d = Vector(to) - Vector(eye); cam.location = eye; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(wide); cam.data.clip_end = 600; h = math.atan2(-d.y, -d.x) + math.radians(90 - sa); e = math.radians(35); sun.rotation_euler = Vector((math.cos(h)*math.cos(e), math.sin(h)*math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
        sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = os.path.join(os.path.abspath(a[1]), name + '.jpg'); bpy.ops.render.render(write_still=True); print('picture', name, flush=True)
        for q in new: bpy.data.objects.remove(q)


main()
