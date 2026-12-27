"""Cuts every tree, lamp, sign, bench and bin of the city into the pieces it breaks into: a stump that stays, logs, parts of the crown, parts of a post, planks.
The pieces lie exactly where they are in the whole thing, so the game can change one for the other and nobody sees it. BakuBreak.cpp throws them.
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P art/pieces/pieces.py
Out: art/pieces/<File>Pieces.glb, one for each file they come from (so the names of the paints stay), with shapes named <Shape>__<number>, and an s at the end for the one that stays in the ground."""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILES = {"astra/Promenade": "Bench Bin Lyre", "bigroads/BigRoads": "LampRoadFour LampRoadOne LampRoadTee LampRoadTwo", "seafront/Shore": "BenchLong PalmPlanter",
    "street/Street": "BinOrange BinYard FlowerPot Bollard JunctionBox LampOne LampTwin LightArm LightBox LightPost PlanterStone PoleConcrete PoleWood Sign*",
    "trees/Trees": "AcaciaA BushCloud BushRound CypressA CypressB CypressC EldarPineA EldarPineB EldarPineC EldarPineD HedgePiece MulberryA OliveA OliveB PalmA PalmB PlaneA PlaneB",
    "spans/Quay": "BenchQuay BinQuay LampQuay PlanterQuay",
    "yards/Yards": "YardBench YardFenceLow YardTyre"}
SOFT = ("Leaves", "Leaf", "Needles")

def near(points, k, seed):
    """k middles that lie apart, then five rounds of moving each to the middle of what is nearest."""
    dice = random.Random(seed); mids = [dice.choice(points)]
    while len(mids) < k: mids.append(max(dice.sample(points, min(400, len(points))), key=lambda p: min((p - m).length for m in mids)))
    for _ in range(5):
        sums = [[Vector(), 0] for _ in mids]
        for p in points:
            i = min(range(k), key=lambda i: (p - mids[i]).length_squared); sums[i][0] += p; sums[i][1] += 1
        mids = [s / n if n else m for (s, n), m in zip(sums, mids)]
    return mids

def cut(bm, heights=(), across=(), seed=0):
    """New edges at these heights and at these places across. A break is never level: every plane leans a little."""
    dice = random.Random(seed); planes = []
    for z in heights: planes.append((Vector((0, 0, z)), Vector((dice.uniform(-.35, .35), dice.uniform(-.35, .35), 1)).normalized()))
    for x in across: planes.append((Vector((x, 0, 0)), Vector((1, dice.uniform(-.2, .2), dice.uniform(-.2, .2))).normalized()))
    for co, no in planes: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no)
    return planes

def side(p, planes): return sum((p - co).dot(no) > 0 for co, no in planes)

def islands(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f in seen: continue
        stack, one = [f], []; seen.add(f)
        while stack:
            g = stack.pop(); one.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h not in seen: seen.add(h); stack.append(h)
        out.append(one)
    return out

def plan(name, bm, soft):
    """Which piece every face goes to. Returns a list and the number of the piece that stays, or None."""
    box = [v.co for v in bm.verts]; low, high = min(p.z for p in box), max(p.z for p in box); tall = high - low
    wide = max(p.x for p in box) - min(p.x for p in box)
    seed = sum(map(ord, name)); mid = lambda f: f.calc_center_median()
    if name.startswith(("Acacia", "Mulberry", "Olive", "Plane", "Eldar", "Cypress", "Palm")) and name != "PalmPlanter":
        leaves = [mid(f) for f in bm.faces if soft(f)] or [mid(f) for f in bm.faces if mid(f).z > low + tall * .55]
        starts = sorted(p.z for p in leaves)[len(leaves) // 12]
        starts = max(1.4, min(starts, tall * .55)); steps = max(1, round((starts - .45) / 1.3))
        planes = cut(bm, [.45 + (starts - .45) * i / steps for i in range(steps + 1)], seed=seed)
        crowns = near(leaves, 7 if tall > 6 else 5, seed)
        out = []
        for f in bm.faces:
            p = mid(f); s = side(p, planes)
            if soft(f) or s > steps: s = steps + 1 + min(range(len(crowns)), key=lambda i: (p - crowns[i]).length_squared)
            out.append(s)
        return out, 0
    if name.startswith(("Bush", "Hedge")):
        mids = near([mid(f) for f in bm.faces], 4, seed)
        return [min(range(4), key=lambda i: (mid(f) - mids[i]).length_squared) for f in bm.faces], None
    if name.startswith(("Lamp", "LightPost", "Lyre", "Pole")):
        planes = cut(bm, [.22, .22 + (tall - .22) * .34, .22 + (tall - .22) * .68], seed=seed)
        return [side(mid(f), planes) for f in bm.faces], 0
    if name.startswith("Sign"):
        planes = cut(bm, [.12, tall * .5], seed=seed); return [side(mid(f), planes) for f in bm.faces], 0
    if name.startswith(("Bench", "YardBench")):
        parts = islands(bm); where = {}
        mids = near([sum((mid(f) for f in one), Vector()) / len(one) for one in parts], min(6, len(parts)), seed) if len(parts) > 2 else None
        if mids is None:
            planes = cut(bm, across=[-wide / 6, wide / 6], seed=seed); return [side(mid(f), planes) for f in bm.faces], None
        for one in parts:
            c = sum((mid(f) for f in one), Vector()) / len(one); i = min(range(len(mids)), key=lambda i: (c - mids[i]).length_squared)
            for f in one: where[f] = i
        return [where[f] for f in bm.faces], None
    if name.startswith(("LightBox", "YardFenceLow", "PlanterStone", "PlanterQuay", "PalmPlanter", "FlowerPot", "BinYard")):
        n = 4 if wide > 1.5 else 3; planes = cut(bm, across=[min(p.x for p in box) + wide * i / n for i in range(1, n)], seed=seed); more = cut(bm, [low + tall * .5], seed=seed + 1)
        return [side(mid(f), planes) * 2 + side(mid(f), more) for f in bm.faces], None
    if name.startswith(("JunctionBox", "Bin")):
        planes = cut(bm, [low + tall * .55], seed=seed); return [side(mid(f), planes) for f in bm.faces], None
    return [0] * len(bm.faces), None

def main():
    count, size, coloured = {}, 0, set()
    for path, names in FILES.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        made, before = [], set()
        bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "art", path + ".glb"))
        came = [o for o in bpy.data.objects if o not in before]
        want = names.split()
        for o in came:
            if o.type != "MESH" or not any(o.name == n or (n.endswith("*") and o.name.startswith(n[:-1])) for n in want): continue
            name = o.name; me = o.data; mats = [m.name.split(".")[0] if m else "" for m in me.materials]
            bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
            soft = lambda f: mats[f.material_index].startswith(SOFT) if mats else False
            ids, stays = plan(name, bm, soft)
            assert len(ids) == len(bm.faces), name
            tag = bm.faces.layers.int.new("piece")
            for f, i in zip(bm.faces, ids): f[tag] = i
            for k in sorted(set(ids)):
                one = bm.copy(); t = one.faces.layers.int["piece"]
                bmesh.ops.delete(one, geom=[f for f in one.faces if f[t] != k], context="FACES")
                # The broken ends are closed, or one looks into a hollow trunk.
                hard = [x for x in one.edges if x.is_boundary and not soft(x.link_faces[0])]
                if hard:
                    try: ends = bmesh.ops.holes_fill(one, edges=hard, sides=40)["faces"]
                    except RuntimeError: ends = []
                    # A new end takes the colours of the walls it closes, by itself it is black.
                    for layer in list(one.loops.layers.float_color.values()) + list(one.loops.layers.color.values()):
                        for f in ends:
                            for l in f.loops:
                                wall = next((q for q in l.vert.link_loops if q.face not in ends), None)
                                if wall: l[layer] = wall[layer]
                if len(one.faces) < 2: one.free(); continue
                one.faces.layers.int.remove(t)
                new = bpy.data.meshes.new(f"{name}__{k}{'s' if k == stays else ''}"); one.to_mesh(new); one.free()
                # The colours came along, but only the active ones are written, and a new mesh has none that is active: every lamp and leaf broke into white pieces.
                if me.color_attributes:
                    n = me.color_attributes.active_color_name or me.color_attributes[0].name
                    new.color_attributes.active_color_name = n; new.color_attributes.render_color_index = list(new.color_attributes.keys()).index(n); coloured.add(new.name)
                for m in me.materials: new.materials.append(m)
                p = bpy.data.objects.new(new.name, new); made.append(p); count[name] = count.get(name, 0) + 1
            bm.free()
        for o in came: bpy.data.objects.remove(o, do_unlink=True)
        for p in made: bpy.context.scene.collection.objects.link(p)
        # Pictures are not needed: in the game a piece gets the paint of the thing it came from, by the name of the paint.
        for m in bpy.data.materials:
            if m.use_nodes:
                for n in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]: m.node_tree.nodes.remove(n)
        out = os.path.join(ROOT, "art/pieces", os.path.basename(path) + "Pieces.glb")
        bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_animations=False)
        size += os.path.getsize(out)
        with open(out, "rb") as f: head = f.read(20); written = json.loads(f.read(int.from_bytes(head[12:16], "little")))
        white = [m["name"] for m in written["meshes"] if m["name"] in coloured and not all("COLOR_0" in q["attributes"] for q in m["primitives"])]
        assert not white, f"{out}: {len(white)} pieces lost their colours, {white[:5]}"
    print("PIECES:", sum(count.values()), "of", len(count), "things,", size // 1024, "kB")
main()
