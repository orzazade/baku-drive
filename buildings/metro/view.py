"""Puts a station together from its list and takes test pictures, lit only by the lamps in pieces.json.
nice blender -b --factory-startup -P metro/view.py -- <Metro.glb> <picture.jpg> eye=x,y,z to=x,y,z [wide=65] [w=1200] [h=800] [samples=96] [bright=0] [day=1] [station=metro/station.json] [table=metro/pieces.json] [far=60] [shots=file]
Several pieces files: a.glb,b.glb, and table=a.json,b.json. far: pieces and lamps farther than this from the eye are left out. shots: a file with lines "picture.jpg eye=... to=... wide=... bright=...", all from one loading."""
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
from mathutils import Vector, Matrix
import view as kitview, glb


def kelvin(t):
    """The colour of a lamp, linear, brightest part 1."""
    t = t/100; r = 1. if t <= 66 else 1.292936*(t - 60)**-.1332; g = .390082*math.log(t) - .631841 if t <= 66 else 1.129891*(t - 60)**-.0755; b = 1. if t >= 66 else .543207*math.log(max(t - 10, 1.01)) - 1.196254; q = [min(max(x, 0), 1)**2.2 for x in (r, g, b)]; m = max(q); return [x/m for x in q]


def place(e): return Matrix.Translation((e['x'], e['y'], e['z']))@Matrix.Rotation(math.radians(e.get('turn', 0)), 4, 'Z')


def steps(doc, table):
    """The steps of the escalators, one every 40.5 cm along the path of the pieces."""
    out = []
    for d in doc.get('escalators', []):
        if d['step'] not in table or any(k not in table for k in d['pieces']): continue
        P, x, z = [], 0., 0.
        for k in d['pieces']: P += [(x + a, z + b) for a, b in table[k]['path'] if not P or x + a > P[-1][0] + 1e-6]; x += table[k]['length']; z += table[k]['rise']
        run = [0.]; [run.append(run[-1] + math.dist(a, b)) for a, b in zip(P[:-1], P[1:])]; i, s = 0, 0.; c, n = math.cos(math.radians(d['turn'])), math.sin(math.radians(d['turn'])); a = d['start']
        while s < run[-1]:
            while run[i + 1] < s: i += 1
            t = (s - run[i])/(run[i + 1] - run[i]); u, w = (P[i][k] + (P[i + 1][k] - P[i][k])*t for k in (0, 1)); out.append(dict(name=d['step'], x=a[0] + c*u - n*d['y'], y=a[1] + n*u + c*d['y'], z=a[2] + w, turn=d['turn'])); s += d['every']
    return out


def main():
    a, o = glb.options(sys.argv); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for f in a[0].split(','): bpy.ops.import_scene.gltf(filepath=os.path.abspath(f))
    home = {x.name: x for x in sc.objects if x.type == 'MESH'}; table = {t['name']: t for f in o.get('table', os.path.join(HERE, 'pieces.json')).split(',') for t in json.load(open(f))}; doc = json.load(open(o.get('station', os.path.join(HERE, 'station.json'))))
    for x in home.values(): x.hide_render = True
    for m in bpy.data.materials:
        b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if b and m.name == 'Lamp': b.inputs['Emission Color'].default_value = (1, .90, .74, 1); b.inputs['Emission Strength'].default_value = float(o.get('glow', 6))
    shots = [[a[1], o]] if len(a) > 1 else []
    if 'shots' in o:
        for l in open(o['shots']):
            q = l.split()
            if q and q[0][0] != '#': shots.append([q[0], {**o, **dict(x.split('=', 1) for x in q[1:])}])
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
    if 'day' in o:          # stations in the open: grey sky and a soft sun
        b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.62, .74, .95, 1); b.inputs[1].default_value = float(o['day']); q = bpy.data.lights.new('sun', 'SUN'); q.energy = 3.2*float(o['day']); q.angle = .03; q = bpy.data.objects.new('sun', q); q.rotation_euler = (math.radians(48), 0, math.radians(float(o.get('sun', 215)))); sc.collection.objects.link(q)
    made = []; kinds = {}; doc['pieces'] += steps(doc, table)
    for e in doc['pieces']:
        if e['name'] not in home: print('not in the file:', e['name']); continue
        c = home[e['name']].copy(); c.matrix_world = place(e)@home[e['name']].matrix_world; sc.collection.objects.link(c); made.append((c, place(e)@Vector([sum(table[e['name']]['size'][k])/2 for k in 'xyz']), max(b - a_ for a_, b in table[e['name']]['size'].values())/2))
        for l in table[e['name']]['lights']:
            k = (l['lumen'], l['warm'], tuple(l['size']))
            if k not in kinds: q = bpy.data.lights.new('l', 'AREA'); q.shape = 'RECTANGLE'; q.size, q.size_y = [max(s, .02) for s in l['size']]; q.color = kelvin(l['warm']); q.energy = l['lumen']/178; kinds[k] = q
            q = bpy.data.objects.new('l', kinds[k]); look = (place(e).to_3x3()@Vector(l.get('look', (0, 0, -1)))).normalized(); x = (place(e).to_3x3()@Vector(l.get('along', (1, 0, 0)))).normalized(); y = (-look).cross(x).normalized(); x = y.cross(-look); R = Matrix((x, y, -look)).transposed().to_4x4(); q.matrix_world = Matrix.Translation(place(e)@Vector(l['at']))@R; q.visible_camera = q.visible_glossy = False; sc.collection.objects.link(q); made.append((q, q.matrix_world.translation.copy(), 0))
    C = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', C); sc.collection.objects.link(co); C.clip_start = .02; sc.camera = co; C.sensor_fit = 'HORIZONTAL'
    sc.render.engine = 'CYCLES'; sc.cycles.device = kitview.card(); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.diffuse_bounces = 6; sc.cycles.glossy_bounces = 5; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 6; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.use_persistent_data = True; sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_temperature = float(o.get('white', 3650)); sc.view_settings.white_balance_tint = 0
    for path, o in shots:
        at, to = [Vector([float(x) for x in o[k].split(',')]) for k in ('eye', 'to')]; far = float(o.get('far', 60)); t0 = time.time()
        for c, mid, r in made: c.hide_render = (mid - at).length - r > far
        co.location = at; co.rotation_euler = (at - to).to_track_quat('Z', 'Y').to_euler(); C.angle = math.radians(float(o.get('wide', 65))); C.shift_y = float(o.get('shift', 0)); sc.cycles.samples = int(o.get('samples', 96)); sc.render.resolution_x, sc.render.resolution_y = int(o.get('w', 1200)), int(o.get('h', 800)); sc.view_settings.white_balance_temperature = float(o.get('white', 3650)); sc.view_settings.exposure = float(o.get('bright', 0)); sc.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True); print(f'picture {path} {time.time() - t0:.0f} s', flush=True)


main()
