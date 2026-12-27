"""Pictures of the lanes as a walker sees them: the houses of ../old-city/plan.json with the pictures of LaneKit.glb, round the places one names.
blender -b --factory-startup -P street.py -- glbs=<folder with the .glb files> sky=<picture of a sky> out=<folder> "name@((x, y, height), (x, y, height), degrees, (w, h))" ...
at=Name,x,y,turn;Name,x,y,turn: these files with their own pictures. row=LaneRow01,LaneRow02: these houses side by side instead of the plan. Heights count from the street. The ground is level unless `hills` is given (old-city/land.py knows the slope only round the tower)."""
import bpy, sys, os, json, time
import numpy as np
from math import radians, atan2, hypot
from mathutils import Matrix, Vector
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'old-city'), os.path.join(up, 'kit')]
import scene, land
TINTED = ('HeroStone', 'HeroRough', 'HeroCoat')
def load(f):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in old]; return [o for o in new if o.type == 'MESH']
def tintable(m):
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color']; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; i = nt.nodes.new('ShaderNodeObjectInfo'); A, B, R = x.inputs[6], x.inputs[7], x.outputs[2]
    if s.links: nt.links.new(s.links[0].from_socket, A)
    else: A.default_value = s.default_value
    nt.links.new(i.outputs['Color'], B); nt.links.new(R, s)
def paving():
    m = bpy.data.materials.new('paving'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); c = nt.nodes.new('ShaderNodeTexCoord'); g = nt.nodes.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (.22, .22, .22); g.inputs['Rotation'].default_value = (0, 0, .7); nt.links.new(c.outputs['Object'], g.inputs[0])
    for k, i in (('color', 'Base Color'), ('orm', 'Roughness')):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(up, 'shirvanshah-palace', 'textures', f'pave_{k}.jpg')); nt.links.new(g.outputs[0], t.inputs[0])
        if k == 'orm': t.image.colorspace_settings.name = 'Non-Color'; q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], b.inputs[i])
        else: x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; x.inputs[7].default_value = (.42, .39, .35, 1); nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(x.outputs[2], b.inputs[i])
    return m
def main():
    names, opt = scene.options(); hills = 'hills' in names; names = [n for n in names if n != 'hills']; high = (lambda x, y: float(land.height(x, y))) if hills else (lambda x, y: 0.); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; import view; S.cycles.device = view.card(); S.cycles.samples = int(opt.get('samples', 48)); S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.render.use_persistent_data = True
    try: S.cycles.denoiser = 'OPTIX'
    except TypeError: pass
    K = {}
    for o in load(os.path.join(opt['glbs'], 'LaneKit.glb')):
        for s in o.material_slots: K[s.material.name.split('.')[0]] = s.material
        o.hide_render = True
    for k in TINTED: tintable(K[k])
    eyes = [(n.split('@', 1)[0], eval(n.split('@', 1)[1])) for n in names]; H = []
    if 'row' in opt:
        x = 0.; import family
        for n in opt['row'].split(','): f = family.F[n]; H.append((n, x + f['W']/2, 0., 0., 0., (1, 1), (1, 1, 1))); x += f['W'] + float(opt.get('gap', 0.))
    elif 'at' in opt: H = [(q[0], *map(float, q[1:3]), high(float(q[1]), float(q[2])), float(q[3]), (1, 1), (1, 1, 1)) for q in (v.split(',') for v in opt['at'].split(';'))]
    else:
        P = json.load(open(opt.get('plan', os.path.join(up, 'old-city', 'plan.json')))); far = float(opt.get('far', 85))
        for h in P['houses']:
            x, y = land.world(h['lat'], h['lon'])
            if any(hypot(x - e[0][0], y - e[0][1]) < far for _, e in eyes): H.append((h['house'], x, y, high(x, y), h['turn'], h['stretch'], h['tone']))
    M = {}
    for n, x, y, z, turn, st, tone in H:
        f = os.path.join(opt['glbs'], n + '.glb')
        if n not in M:
            M[n] = [o.data for o in load(f)] if os.path.exists(f) else None
            for o in [o for o in bpy.data.objects if o.data in (M[n] or [])]: bpy.data.objects.remove(o)
            for me in M[n] or []:
                for i, mt in enumerate(me.materials):
                    k = mt.name.split('.')[0]
                    if k in K and n.startswith('Lane'): me.materials[i] = K[k]
        for me in M[n] or []: o = bpy.data.objects.new(n, me); S.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(-radians(turn), 4, 'Z') @ Matrix.Diagonal((*st, 1, 1)); o.color = (*tone, 1)
    for m in bpy.data.materials: m.use_backface_culling = False
    if not hills: bpy.ops.mesh.primitive_plane_add(size=3000); bpy.context.object.data.materials.append(paving())
    else:
        X = [e[0][0] for _, e in eyes]; Y = [e[0][1] for _, e in eyes]; scene.ground([], [], min(X) - 130, max(X) + 130, min(Y) - 130, max(Y) + 130, 1.)
    scene.light(opt); S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = float(opt.get('ev', 0.)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 3000; os.makedirs(opt['out'], exist_ok=True); g = high
    for n, (a, b, deg, size) in eyes:
        a, b = [Vector((q[0], q[1], g(q[0], q[1]) + q[2])) for q in (a, b)]; cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = radians(deg); c = float(opt.get('scale', .6)); S.render.resolution_x, S.render.resolution_y = int(size[0]*c), int(size[1]*c); S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 90; S.render.filepath = os.path.join(opt['out'], n + '.jpg'); bpy.ops.render.render(write_still=True); print(n, len(H), 'houses', round(time.time() - t0), 's', flush=True)
if __name__ == '__main__': sys.path.insert(0, here); main()
