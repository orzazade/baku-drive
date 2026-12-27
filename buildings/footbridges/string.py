"""Puts a whole bridge together and takes pictures of it.
nice blender -b --factory-startup -P footbridges/string.py -- glb=<dir>/Footbridges.glb out=<dir> [kind=Dome] [views=car,pavement,corridor,photo1] [decks=5] [right=5] [banner=1] [size=1920] [samples=64]
The game lays the pieces the same way: `lay` is the rule. Pictures are 16:9 like the photos; the views named photo.. stand where the photo was taken."""
import sys, os, json
from math import radians, pi, sin, cos, tan, atan


def lay(kind, left=5, right=5, down='Left', flights=4, rest_after=2, floor=0., on=False, banner=None):
    """[(piece, x, y, z, degrees)] for a bridge along x with its middle pillar at 0. down: which way the stairs go at the right end, seen in the way one walks; the left end is the same bridge walked the other way."""
    out = [(kind + 'Middle', 0, 0, floor, 0), (kind + 'Pillar', 0, 0, floor, 0)] + [(kind + 'Deck', 4 + 4*i, 0, floor, 0) for i in range(right)] + [(kind + 'Deck', -4 - 4*i, 0, floor, 180) for i in range(left)]
    for n, turn in ((right, 0), (left, 180)):
        g = 1 if turn == 0 else -1; x = 4 + 4*n; s = down if g > 0 else {'Left': 'Right', 'Right': 'Left'}[down]
        if on: out.append((kind + 'HeadOn', x*g, 0, floor, turn)); at, way = (x + 4, 0.), 0
        else: out.append((kind + 'Head' + s, x*g, 0, floor, turn)); at, way = (x + 2, 2. if s == 'Left' else -2.), 90 if s == 'Left' else -90
        z, d = floor, 0.; c, t = cos(radians(way)), sin(radians(way)); put = lambda name: out.append((name, (at[0] + c*d)*g, (at[1] + t*d)*g, z, turn + way))
        for i in range(flights):
            put(kind + 'Flight'); d += 3; z -= 1.5
            if i + 1 == rest_after and i + 1 < flights: put(kind + 'Rest'); d += 1.5
        put(kind + 'Foot')
    if banner: out += [(f'Banner{banner}', 11, -1.86, floor + .12, 0), (f'Banner{banner % 3 + 1}', -11, -1.86, floor + .12, 0)]
    return out


def main():
    import bpy
    import numpy as np
    from mathutils import Vector as V, Matrix as M
    o = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a); out = o.get('out', '.'); kind = o.get('kind', 'Dome'); views = o.get('views', 'car,pavement,corridor').split(','); w = int(o.get('size', 1920))
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(o['glb'])); part = {x.name: x for x in bpy.context.selected_objects}; s = bpy.context.scene
    for m in bpy.data.materials:       # the shade in the corners
        if not m.node_tree or 'Principled BSDF' not in m.node_tree.nodes: continue
        t = m.node_tree; b = t.nodes['Principled BSDF'].inputs['Base Color']; a = t.nodes.new('ShaderNodeVertexColor'); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; own = tuple(b.default_value); q = [i for i in x.inputs if i.type == 'RGBA']
        a.layer_name = next(iter(part.values())).data.color_attributes[0].name
        if b.is_linked: t.links.new(b.links[0].from_socket, q[0])
        else: q[0].default_value = own
        t.links.new(a.outputs[0], q[1]); t.links.new([i for i in x.outputs if i.type == 'RGBA'][0], b)
    if 'milky' in o:       # what the sheets do in life and what the game can do: light comes through
        t = bpy.data.materials['Roof'].node_tree; b = t.nodes['Principled BSDF']; e = t.nodes['Material Output']; g, x, h = t.nodes.new('ShaderNodeBsdfTranslucent'), t.nodes.new('ShaderNodeAddShader'), t.nodes.new('ShaderNodeBsdfTransparent'); y = t.nodes.new('ShaderNodeMixShader'); k = t.nodes.new('ShaderNodeNewGeometry')
        g.inputs[0].default_value = (.36, .355, .31, 1); t.links.new(b.outputs[0], x.inputs[0]); t.links.new(g.outputs[0], x.inputs[1]); t.links.new(k.outputs['Backfacing'], y.inputs[0]); t.links.new(x.outputs[0], y.inputs[1]); t.links.new(h.outputs[0], y.inputs[2]); t.links.new(y.outputs[0], e.inputs[0])
    F = 6.4; plan = lay(kind, int(o.get('left', o.get('decks', 5))), int(o.get('right', o.get('decks', 5))), o.get('down', 'Right'), int(o.get('flights', 4)), int(o.get('rest', 2)), F, 'on' in o, int(o.get('banner', 0)))
    for name, x, y, z, a in plan:
        c = bpy.data.objects.new(name, part[name].data); s.collection.objects.link(c); c.matrix_world = M.Translation((x, y, z))@M.Rotation(radians(a), 4, 'Z')
    for x in part.values(): x.hide_render = True
    def ground(name, rgb, x0, x1, y0, y1, z, noise=.12):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z - .5)); b = bpy.context.object; b.scale = (x1 - x0, y1 - y0, 1); m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; p.inputs['Roughness'].default_value = .9
        c, t, r = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValToRGB'); t.inputs['Scale'].default_value = .7; t.inputs['Detail'].default_value = 12; g = n.new('ShaderNodeNewGeometry'); l.new(g.outputs['Position'], t.inputs['Vector']); r.color_ramp.elements[0].color = (*[v*(1 - noise*2) for v in rgb], 1); r.color_ramp.elements[1].color = (*[v*(1 + noise*2) for v in rgb], 1); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .7; l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs['Base Color']); b.data.materials.append(m)
    edge = 4 + 4*int(o.get('right', o.get('decks', 5))) - 1.2; back = 4 + 4*int(o.get('left', o.get('decks', 5))) - 1.2
    ground('Asphalt', (.17, .165, .15), -400, 400, -400, 900, 0); ground('Verge', (.20, .19, .16), -2, 2, -400, 900, .16); ground('Pavement', (.36, .34, .30), edge, 400, -400, 900, .15); ground('Pavement2', (.36, .34, .30), -400, -back, -400, 900, .15)
    for x in (6, 10.5): 
        for i in range(-12, 40): ground('Paint', (.6, .6, .58), x - .07, x + .07, i*9, i*9 + 3, .006, .05)
    s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; k = 'METAL' if sys.platform == 'darwin' else 'OPTIX'; p.compute_device_type = k; p.get_devices()
    for d in p.devices: d.use = d.type == k
    c = s.cycles; c.device = 'GPU'; c.samples = int(o.get('samples', 64)); c.max_bounces = 5; c.use_denoising = 'denoise' in o; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92; s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = float(o.get('exposure', .6))
    s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; t = s.world.node_tree; co, se, ra = [t.nodes.new('ShaderNode' + n) for n in ('TexCoord', 'SeparateXYZ', 'ValToRGB')]; e = ra.color_ramp.elements; e[0].color, e[1].color, e[1].position = (.42, .62, .88, 1), (.07, .22, .62, 1), .5; t.links.new(co.outputs['Generated'], se.inputs[0]); t.links.new(se.outputs[2], ra.inputs[0]); t.links.new(ra.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .9
    a, h, power = [float(v) for v in o.get('sun', '215,33,3.4').split(',')]; L = bpy.data.lights.new('Sun', 'SUN'); L.energy, L.color, L.angle = power, (1, .94, .84), .0093; l = bpy.data.objects.new('Sun', L); s.collection.objects.link(l); a, h = radians(a), radians(h); l.rotation_euler = V((sin(a)*cos(h), cos(a)*cos(h), sin(h))).to_track_quat('Z', 'Y').to_euler()       # degrees clockwise from +y
    eye = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye')); s.collection.objects.link(eye); s.camera = eye; eye.data.sensor_width = 36; eye.data.sensor_fit = 'HORIZONTAL'; hx = 4 + 4*int(o.get('right', o.get('decks', 5))) + 2
    # place, (yaw to the right, up, roll) in radians or a point to look at, focal length in pixels of a 1920 picture
    side = -1 if o.get('down', 'Right') == 'Right' else 1
    spots = {'car': ((8, -40, 1.4), V((9, 0, 4.4)), 1722), 'pavement': ((hx - 5.5, side*21, 1.75), V((hx, side*4, 3.4)), 1150), 'corridor': ((hx - 7, .3, F + 1.65), V((0, -.1, F + 1.5)), 1000), 'under': ((9, -12, 1.4), V((2, 0, 5.6)), 1000), 'above': ((hx + 14, -30, 19), V((hx - 9, 0, 5)), 1300), 'stairs': ((hx + 8, side*17, 1.7), V((hx, side*8, 4)), 1200)}
    if 'spots' in o: spots.update({k: (tuple(v[0]), V(v[1]) if len(v) == 3 and isinstance(v[1], list) and v[2] > 100 and len(v[1]) == 3 and o.get('aim') else v[1], v[2]) for k, v in json.load(open(o['spots'])).items()})
    for v in views:
        at, to, f = spots[v]; eye.location = at
        if isinstance(to, V): eye.rotation_euler = (to - V(at)).to_track_quat('-Z', 'Y').to_euler()
        else: yaw, up, roll = to; eye.matrix_world = M.Translation(at)@M.Rotation(-yaw, 4, 'Z')@M.Rotation(pi/2 + up, 4, 'X')@M.Rotation(-roll, 4, 'Z')
        eye.data.lens = f/1920*36; s.render.resolution_x, s.render.resolution_y = w, int(w*.5625); s.render.filepath = os.path.join(os.path.abspath(out), f"{o.get('name', kind)}_{v}.jpg"); bpy.ops.render.render(write_still=True)


if __name__ == '__main__': main()
