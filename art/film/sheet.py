"""The paper as a thing: Blender -b -P art/film/sheet.py -- <out.fbx>. 42 x 29.7 cm, once folded in eight: it lies on its folds and never quite flat. Its zero is the middle, up is z."""
import bpy, math, sys
out = sys.argv[sys.argv.index('--') + 1]; NX, NY = 96, 64; L, B = 42.0, 29.7
bpy.ops.wm.read_factory_settings(use_empty=True)
def high(u, v):
    fold = lambda t, n: abs((t * n) % 2 - 1)                                # 1 on every second fold, 0 on the others
    z = .55 * fold(u, 4) + .5 * fold(v, 2) * (1 - .3 * u) + .35 * math.sin(u * 5 + v * 3)
    lift = max(0, u - .80) / .2; lift2 = max(0, .16 - v) / .16              # two corners stand up a little: the wind
    return z + 2.6 * lift ** 2 * max(0, 1 - 1.6 * v) + 1.0 * lift2 ** 2 * (1 - u)
V = [((i / NX - .5) * L / 100, (j / NY - .5) * B / 100, high(i / NX, j / NY) / 100) for j in range(NY + 1) for i in range(NX + 1)]
F = [(a, a + 1, a + NX + 2, a + NX + 1) for j in range(NY) for i in range(NX) for a in (j * (NX + 1) + i,)]
m = bpy.data.meshes.new('Paper'); m.from_pydata(V, [], F); uv = m.uv_layers.new(name='UVMap')
for l in m.loops: i, j = l.vertex_index % (NX + 1), l.vertex_index // (NX + 1); uv.data[l.index].uv = (i / NX, j / NY)
for p in m.polygons: p.use_smooth = True
m.materials.append(bpy.data.materials.new('Sheet')); o = bpy.data.objects.new('Paper', m); bpy.context.scene.collection.objects.link(o)
bpy.ops.export_scene.fbx(filepath=out, use_selection=False, object_types={'MESH'}, mesh_smooth_type='FACE', axis_forward='-Y', axis_up='Z')
print('SHEET OK')
