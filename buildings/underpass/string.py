"""Puts one whole underpass together out of the list and takes pictures of it.
nice blender -b --factory-startup -P underpass/string.py -- glb=<dir>/Underpass.glb out=<dir> net=<id or part of a station's name> [style=Sand] [views=passage,back,corner,entry,stairs,foot,up,street,side,above,opposite] [mouth=0|long] [at=0|long] [night=1] [size=1600] [samples=96] [name=...] [spots=<file.json>]
Where the pieces lie: `whole` in lay.py, no other rule. mouth, at: which mouth, which passage (they are numbered). Inside only the lamps of pieces.json give light."""
import sys, os, json
from math import radians, pi, sin, cos, hypot
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import lay, terrain, importlib.util
q = importlib.util.spec_from_file_location('every', os.path.join(HERE, 'all.py')); every = importlib.util.module_from_spec(q); q.loader.exec_module(every)

# as a camera sees them that is set to the lamps
COLOUR = {3600: (1, .84, .66), 4000: (1, .90, .78), 4200: (1, .93, .84), 4300: (1, .94, .86), 4500: (1, .96, .90), 4600: (1, .96, .91), 6000: (.92, .95, 1)}


def main():
    import bpy
    import numpy as np
    from mathutils import Vector as V, Matrix as M
    o = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a); out = o.get('out', '.'); views = o.get('views', 'passage,stairs').split(','); w = int(o.get('size', 1600)); night = 'night' in o
    kind, title, net = next(n for n in every.nets() if o['net'].lower() in n[1].lower()); plan, n = lay.whole(net, title); st = o.get('style') or every.style(kind, title); print(kind, title, st, len(plan), 'pieces; gaps:', lay.gaps(plan), 'clashes:', lay.clashes(plan))
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(o['glb'])); part = {x.name: x for x in bpy.context.selected_objects}; s = bpy.context.scene; table = {t['name']: t for t in json.load(open(o.get('table', os.path.join(HERE, 'pieces.json'))))}
    for m in bpy.data.materials:
        if not m.node_tree or 'Principled BSDF' not in m.node_tree.nodes: continue
        t = m.node_tree; p = t.nodes['Principled BSDF']
        if m.name == 'Lamp': p.inputs['Emission Strength'].default_value = 9.; continue
    lamps = []
    for name, x, y, z, a, sx, sy in every.dressed(plan, st, kind, title) if 'bare' not in o else [(every.named(p, st), *v) for p, *v in plan]:
        if name not in part: print('no piece', name); continue
        c = bpy.data.objects.new(name, part[name].data); s.collection.objects.link(c); m = c.matrix_world = M.Translation((x, y, z))@M.Rotation(radians(a), 4, 'Z')@M.Diagonal((sx, sy, 1, 1))
        for l in table[name]['lights']: lamps.append((m@V(l['at']), l, a))
    for x in part.values(): x.hide_render = True
    # ---- where to stand
    ways = [i for i in plan if i[0] in ('Passage', 'PassageWide')]; mouths = [i for i in plan if i[0] == 'Mouth']; spots = {}
    if ways:
        ahead = lambda i: sum(4*j[5] for j in plan if j[0] in ('Passage', 'PassageB', 'PassageWide') and abs(j[4] - i[4]) < .1 and abs((j[1] - i[1])*sin(radians(i[4])) - (j[2] - i[2])*cos(radians(i[4]))) < .1 and (j[1] - i[1])*cos(radians(i[4])) + (j[2] - i[2])*sin(radians(i[4])) > -.1)
        i = max(ways, key=ahead) if o.get('at') == 'long' else ways[int(o.get('at', len(ways)//2)) % len(ways)]; a = radians(i[4]); c, t = cos(a), sin(a); g = lambda u, v, h: V((i[1] + c*u - t*v, i[2] + t*u + c*v, i[3] + h)); far = float(o.get('look', 20)); spots.update(photo=(g(.05, 0, 1.32), g(far, 0, 1.0), 16), passage=(g(.3, -.5, 1.6), g(far, .3, 1.15), 20), back=(g(3.7, .6, 1.6), g(-far, -.2, 1.1), 20), corner=(g(.4, -1.7, 1.55), g(8, 1.6, 1.0), 22))
    def on(k):          # how far one sees along the passage behind a mouth
        c, t = cos(radians(k[4])), sin(radians(k[4])); return sum(4*i[5] for i in plan if i[0] in ('Passage', 'PassageB') and abs((i[1] - k[1])*t - (i[2] - k[2])*c) < .2 and abs(sin(radians(i[4] - k[4]))) < .02 and (i[1] - k[1])*c + (i[2] - k[2])*t > 0)
    k = max(mouths, key=on) if o.get('mouth') == 'long' else mouths[int(o.get('mouth', 0)) % len(mouths)]; print('mouth', mouths.index(k), 'passage behind it', round(on(k)), 'm'); a = radians(k[4]); c, t = cos(a), sin(a); h = lambda u, v, z: V((k[1] + c*u - t*v, k[2] + t*u + c*v, k[3] + z)); own = [i for i in plan if i[0][:-1] in ('Flight', 'Front', 'Rest') and abs(i[3] - k[3]) < .001 and abs((i[4] - k[4] + 180) % 360 - 180) < .1 and abs((i[1] - k[1])*t - (i[2] - k[2])*c) < .1 and -.1 < (i[1] - k[1])*c + (i[2] - k[2])*t < 16]; end = max((i[1] - k[1])*c + (i[2] - k[2])*t + (table[st + i[0]]['hole'][1])*i[5] for i in own); wide = (lay.B if hasattr(lay, 'B') else lay.W/2)*k[6] + .1*k[6]; F = -1.5*max(int(i[0][-1]) for i in own if i[0][:5] == 'Front')
    spots.update(stairs=(h(-.6, .1, 1.7), h(9.5, 0, -2.6), 20), street=(h(-5.5, -6.5, 1.6), h(3, .5, .2), 26), side=(h(3, -11, 1.6), h(4.5, 0, .3), 26), above=(h(-9, -10, 9), h(5, 0, -1), 28), up=(h(end + 1.5, .3, F + 1.6), h(1, 0, .6), 20), entry=(h(end - .5, .15, F + 1.35), h(end + 12, .1, F + 1.05), 17), foot=(h(5.6, .3, -1.5 + 1.6), h(end + 6, 0, F + 1.0), 20), opposite=(h(end + 7, 5, 1.7), h(2, 0, .2), 28))
    if 'spots' in o: spots.update({q: (V(v[0]), V(v[1]), v[2]) for q, v in json.load(open(o['spots'])).items()})
    # ---- the pavement with the hole of this mouth
    def paint(name, rgb, scale, amount=.12):
        m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = .85; g, t, r = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeTexNoise'), N.new('ShaderNodeValToRGB'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 10; L.new(g.outputs['Position'], t.inputs['Vector'])
        for e, f in zip(r.color_ramp.elements, (1 - amount*2, 1 + amount*2)): e.color = (*[v*f for v in rgb], 1)
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .7; L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); return m
    pave, tar = paint('Pavement', (.34, .31, .27), 1.1), paint('Asphalt', (.10, .10, .10), 2.)
    def sheet(u0, u1, v0, v1, z, m): q = bpy.data.meshes.new('Ground'); q.from_pydata([real(h(*u, z)) for u in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [], [(0, 1, 2, 3)]); q.materials.append(m); s.collection.objects.link(bpy.data.objects.new('Ground', q))
    # the pavement slopes as it is measured at this mouth; roads as flat strips in it
    S = terrain.site(net, title); me = min((i for i in n.kind if i in n.P), key=lambda i: hypot(n.P[i][0] - k[1], n.P[i][1] - k[2])); real = lambda v: (v[0], v[1], v[2] - k[3] + S.height(me, v[0], v[1]))
    for x0, y0, x1, y1, b in S.roads:
        l = hypot(x1 - x0, y1 - y0)
        if l < .1 or 'open' in o or terrain.to_line(k[1], k[2], x0, y0, x1, y1) > 45: continue
        u, v = (x1 - x0)/l, (y1 - y0)/l; q = bpy.data.meshes.new('Road'); q.from_pydata([real((x, y, k[3] + .012)) for x, y in ((x0 - v*b/2, y0 + u*b/2), (x0 + v*b/2, y0 - u*b/2), (x1 + v*b/2, y1 - u*b/2), (x1 - v*b/2, y1 + u*b/2))], [], [(0, 1, 2, 3)]); q.materials.append(tar); s.collection.objects.link(bpy.data.objects.new('Road', q))
    if 'open' not in o:
        for q in ((-60, 0, -60, 60), (end, 60, -60, 60), (0, end, -60, -wide), (0, end, wide, 60)): sheet(*q, 0., pave)
    # ---- light
    s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; q = 'METAL' if sys.platform == 'darwin' else 'OPTIX'; p.compute_device_type = q; p.get_devices()
    for d in p.devices: d.use = d.type == q
    c = s.cycles; c.device = 'GPU'; c.samples = int(o.get('samples', 96)); c.max_bounces = 7; c.diffuse_bounces = 5; c.use_denoising = True; c.sample_clamp_indirect = 6; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90; s.view_settings.view_transform = o.get('view', 'AgX')
    s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; b = s.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.42, .58, .85, 1) if not night else (.012, .016, .03, 1); b.inputs[1].default_value = 1.
    if not night: L = bpy.data.lights.new('Sun', 'SUN'); L.energy, L.color, L.angle = 4., (1, .94, .85), .0093; l = bpy.data.objects.new('Sun', L); s.collection.objects.link(l); az, hh = a + radians(float(o.get('sun', 130))), radians(38); l.rotation_euler = V((cos(az)*cos(hh), sin(az)*cos(hh), sin(hh))).to_track_quat('Z', 'Y').to_euler()
    made = {}
    def light(eye):
        for x in [x for x in s.collection.objects if x.name.startswith('L_')]: bpy.data.objects.remove(x)
        for j, (at, l, turn) in enumerate(sorted(lamps, key=lambda q: (q[0] - eye).length)[:160]):
            if (at - eye).length > 60: break
            key = (tuple(l['size']), l['warm'], l['lumen'])
            if key not in made: L = bpy.data.lights.new('L', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = (max(v, .02) for v in l['size']); L.energy = l['lumen']/float(o.get('per_watt', 60)); L.color = COLOUR.get(l['warm'], (1, .85, .7)); made[key] = L
            x = bpy.data.objects.new(f'L_{j}', made[key]); s.collection.objects.link(x); x.matrix_world = M.Translation(at)@M.Rotation(radians(turn), 4, 'Z')@M.Rotation(pi if l.get('up') else 0, 4, 'X'); x.visible_camera = False
    eye = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye')); s.collection.objects.link(eye); s.camera = eye; eye.data.sensor_width = 36; eye.data.clip_start = .05
    for v in views:
        at, to, f = spots[v]; light(at); eye.location = at; eye.rotation_euler = (to - at).to_track_quat('-Z', 'Y').to_euler(); eye.data.lens = float(o.get('lens', f)); inside = v in ('photo', 'entry', 'passage', 'back', 'corner', 'up'); s.view_settings.exposure = float(o.get('exposure', .4 if inside else 1.2 if night else -.2)); s.render.resolution_x, s.render.resolution_y = w, int(w*float(o.get('form', .66)))
        s.render.filepath = os.path.join(os.path.abspath(out), f"{o.get('name', st)}_{v}.jpg"); bpy.ops.render.render(write_still=True); print('saved', s.render.filepath, 'eye', [round(q, 2) for q in at], flush=True)


if __name__ == '__main__': main()
