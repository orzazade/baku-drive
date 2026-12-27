"""Pictures of one piece, for the rounds.  blender -b -t 5 --factory-startup -P see.py -- out=<folder> piece=<Name> [glb=<file>] [fine=.6] [quick=1] [size=700] view=name:turn,away,eye,aim,wide[,sideways] ...
turn: degrees, 0 from the front, 90 from its left as the viewer walks round to the right; away: metres; eye and aim: heights; wide: degrees of the picture's height. sun=<turn>,<up>."""
import bpy, sys, os, time
import numpy as np
from math import radians, sin, cos, tan
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]


def main():
    a = sys.argv[sys.argv.index('--') + 1:]; o = dict(x.split('=', 1) for x in a if not x.startswith('view=')); views = [x[5:].split(':') for x in a if x.startswith('view=')]; os.makedirs(o['out'], exist_ok=True); t0 = time.time()
    if 'glb' in o: path = o['glb']
    else:
        import posed, pack, build; posed.FINE = float(o.get('fine', 1)); p = build.make(o['piece']); t1 = time.time(); S = p.done(quick='quick' in o); path = os.path.join(o['out'], o['piece'] + '.glb'); pack.write(path, [(p.name, S)]); V = np.concatenate([x['V'] for x in S.values()]); print('built', {k: len(x['F']) for k, x in S.items()}, V.min(0).round(2), V.max(0).round(2), f'{t1 - t0:.0f}s + {time.time() - t1:.0f}s')
    for x in list(bpy.data.objects): bpy.data.objects.remove(x)
    bpy.ops.import_scene.gltf(filepath=path)
    for x in list(bpy.data.objects):
        if x.type == 'MESH' and x.name.split('.')[0] != o['piece']: bpy.data.objects.remove(x)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'; sc.cycles.samples = int(o.get('samples', 48)); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(o.get('expo', 0))
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs['Z'], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0., (.62, .72, .86, 1); e[1].position, e[1].color = .7, (.13, .28, .60, 1); bg.inputs[1].default_value = .9
    st, up = map(float, o.get('sun', '-40,38').split(',')); l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = .01; l.color = (1, .95, .87); s = bpy.data.objects.new('sun', l); sc.collection.objects.link(s); from mathutils import Vector; q = Vector((sin(radians(st))*cos(radians(up)), -cos(radians(st))*cos(radians(up)), sin(radians(up)))); s.rotation_euler = q.to_track_quat('Z', 'Y').to_euler()
    me = bpy.data.meshes.new('g'); me.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); sc.collection.objects.link(g); m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.33, .29, .26, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .85; me.materials.append(m)
    c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); sc.camera = cam; c.sensor_fit = 'VERTICAL'; h = int(o.get('size', 700)); sc.render.resolution_y = h; sc.render.image_settings.file_format = 'JPEG'
    for name, v in views:
        v = [float(x) for x in v.split(',')] + [0, 0, 0]; tu, away, eye, aim, wide, side, asp = v[:7]; tu = radians(tu); p = Vector((sin(tu)*away, -cos(tu)*away, eye)); t = Vector((cos(tu)*side, sin(tu)*side, aim)); cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); c.angle = radians(wide); sc.render.resolution_x = int(h*(asp or .7)); sc.render.filepath = os.path.join(o['out'], f"{o['piece']}_{name}.jpg"); bpy.ops.render.render(write_still=True)
    print('done', f'{time.time() - t0:.0f}s')


if __name__ == '__main__': main()
