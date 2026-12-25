"""A quick look at one place of a built city without Unreal: right shapes and colours, plain materials. Seconds, not minutes.
blender -b --factory-startup --python-exit-code 1 --python tools/peek.py -- <city folder> <picture.png> <view name | x y z tox toy toz> [more pictures and views]"""
import bpy, glob, json, math, os, struct, sys
from mathutils import Euler, Matrix, Vector
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index("--") + 1:]
src, jobs, rest = args[0], [], args[1:]
views = {l.split()[0]: [float(x) for x in l.split()[1:7]] for l in open(os.path.join(src, "views.txt")) if l.strip()}
while rest:
    if rest[1] in views: jobs.append((rest[0], views[rest[1]])); rest = rest[2:]
    else: jobs.append((rest[0], [float(x) for x in rest[1:7]])); rest = rest[7:]
city = json.load(open(os.path.join(src, "city.json")))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def material(name, colour_from, dark=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.15 if dark else 0.85
    if dark: b.inputs["Base Color"].default_value = (0.03, 0.04, 0.05, 1); return m
    c = n.new("ShaderNodeVertexColor" if colour_from == "corner" else "ShaderNodeObjectInfo")
    l.new(c.outputs["Color"], b.inputs["Base Color"]); return m
CORNER, OBJECT, GLASS = material("corner", "corner"), material("object", "object"), material("glass", "", True)

def load(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]
def names(path):
    with open(path, "rb") as f: h = f.read(20); return {n.get("name") for n in json.loads(f.read(struct.unpack("<I", h[12:16])[0])).get("nodes", [])}

near = lambda x, y, far: any(math.dist((x, y), (j[1][3], j[1][4])) < far for j in jobs)
tiles = {(int((x - city["west"]) // city["tile"]), int((y - city["south"]) // city["tile"])) for _, v in jobs for x, y in ((v[3], v[4]), (v[0], v[1]))}
for c, r in tiles:
    for path in glob.glob(os.path.join(src, f"tile_{c}_{r}.glb")) + glob.glob(os.path.join(src, f"skin_{c}_{r}.glb")):
        for o in load(path):
            if o.type != "MESH": continue
            if o.data.color_attributes: o.data.materials.clear(); o.data.materials.append(CORNER)

raw, want = open(os.path.join(src, "copies.bin"), "rb").read(), {}
for c in city["copies"]:
    for k in range(c["first"], c["first"] + c["count"]):
        v = struct.unpack_from("<12f", raw, k * 48)
        if near(v[0], v[1], 45.0): want.setdefault(c["part"], []).append(v)
shapes, paths = {}, sorted(glob.glob(os.path.join(root, "art/**/*.glb"), recursive=True), key=lambda p: "/parts/" not in p)
for path in paths:
    # The city calls the parts of photographed houses OwnSill, their file says Sill.
    own = "Own" if "/parts/" in path else ""
    hit = {n for n in names(path) if n and own + n in want and own + n not in shapes}
    if not hit: continue
    for o in load(path):
        if o.type == "MESH" and o.name in hit: shapes[own + o.name] = o.data
        o.hide_render = True
for part, all in want.items():
    if part not in shapes: print("no shape for", part); continue
    data = shapes[part]
    for k, m in enumerate(data.materials): data.materials[k] = GLASS if m and any(w in m.name.lower() for w in ("glass", "glow", "pane", "dark")) else OBJECT
    for v in all:
        o = bpy.data.objects.new(part, data); scene.collection.objects.link(o)
        o.matrix_world = Matrix.LocRotScale(Vector(v[:3]), Euler((0, 0, -math.radians(v[3]))), Vector(v[6:9])); o.color = (*v[9:12], 1)

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.5; scene.collection.objects.link(sun)
scene.world = bpy.data.worlds.new("sky"); scene.world.use_nodes = True; scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.33, 0.40, 0.50, 1)
scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE_NEXT"
scene.view_settings.view_transform = "Standard"; scene.render.resolution_x, scene.render.resolution_y = 1400, 800
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam; cam.data.lens = 26
for path, v in jobs:
    cam.location = v[:3]; cam.rotation_euler = (Vector(v[3:]) - Vector(v[:3])).to_track_quat("-Z", "Y").to_euler()
    # The sun comes over the left shoulder, so everything that sticks out throws a shadow.
    sun.rotation_euler = (0.75, 0, cam.rotation_euler.z - 0.8)
    scene.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
print("PEEK OK", len(jobs), "pictures,", sum(map(len, want.values())), "copies")
