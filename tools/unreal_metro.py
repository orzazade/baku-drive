# Runs inside Unreal: brings in the pieces of the metro (METRO = target/metro with metro.json, Own.glb and glb/*.glb) to /Game/Metro. Ends with METRO PIECES OK.
# Every piece is a shape of its own, x along, y left, z up, zero where the lists say. What one bumps into and the slopes one walks on come from metro.json. One paint for all, an instance of it for each kind.
import glob, json, os, struct, sys, zlib
src, top = os.environ["METRO"], "/Game/Metro"; work = os.path.join(src, "unreal"); parts = json.load(open(os.path.join(src, "metro.json")))["parts"]
# How bright what shines by itself is, in the light under the ground.
GLOW = {"Lamp": 14.0, "Print": 2.2, "Screen": 3.0}

def read(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def write(path, info, data):
    data += b"\0" * (-len(data) % 4); info["buffers"] = [{"byteLength": len(data)}]; text = json.dumps(info).encode(); text += b" " * (-len(text) % 4)
    with open(path, "wb") as f: f.write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(text) + len(data), len(text), 0x4E4F534A) + text + struct.pack("<II", len(data), 0x004E4942) + data)
SIDES = [(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)]
def bodies(name):
    """Eight corners for everything one can touch. A tunnel nobody walks in has none."""
    p = parts.get(name, {}); out = []
    if name.endswith("Bend") or name.startswith(("Room_", "Plate_")): return out
    for h in p.get("hit", []): m, s = h["middle"], h["size"]; out.append([[m[k] + s[k] / 2 * (1 if i >> k & 1 else -1) for k in range(3)] for i in range(8)])
    for r in p.get("ramps", []):
        a, b, w = r["from"], r["to"], r["width"] / 2; l = max(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5, 1e-6); n = [-(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w]
        out.append([[e[0] + n[0] * s, e[1] + n[1] * s, e[2] + z] for z in (-.25, 0) for s in (-1, 1) for e in (a, b)])
    # A list may name the same body twice; Unreal keeps one of them.
    return [b for k, b in enumerate(out) if b not in out[:k]]
def take_apart(path, file):
    """What one sees through apart from what is solid (fine shapes can't be see-through), and beside each piece what one bumps into, by the names Unreal takes for that."""
    info, data = read(path); data = bytearray(data); clear = {k for k, m in enumerate(info["materials"]) if m.get("alphaMode") == "BLEND"}; meshes, extra = [], []
    def add(raw, kind, count, comp, **more):
        while len(data) % 4: data.append(0)
        info["bufferViews"].append({"buffer": 0, "byteOffset": len(data), "byteLength": len(raw)}); data.extend(raw); info["accessors"].append({"bufferView": len(info["bufferViews"]) - 1, "componentType": comp, "count": count, "type": kind, **more}); return len(info["accessors"]) - 1
    def leaf(m, side):
        """The leaf of a ticket gate as a piece of its own, so that it can open: all that lies beside the post."""
        post, away = [], []
        for p in m["primitives"]:
            v, i = info["accessors"][p["attributes"]["POSITION"]], info["accessors"][p["indices"]]; vb, ib = info["bufferViews"][v["bufferView"]], info["bufferViews"][i["bufferView"]]; form, wide = {5121: ("B", 1), 5123: ("H", 2), 5125: ("I", 4)}[i["componentType"]]
            at, step = vb.get("byteOffset", 0) + v.get("byteOffset", 0), vb.get("byteStride", 12); x = [struct.unpack_from("<f", data, at + k * step)[0] * side for k in range(v["count"])]
            n = struct.unpack_from(f"<{i['count']}{form}", data, ib.get("byteOffset", 0) + i.get("byteOffset", 0)); three = [n[k:k + 3] for k in range(0, len(n), 3)]
            for out, those in (away, [t for t in three if min(x[q] for q in t) > .11 and max(x[q] for q in t) > .16]), (post, [t for t in three if not (min(x[q] for q in t) > .11 and max(x[q] for q in t) > .16)]):
                if those: out.append({**p, "indices": add(struct.pack(f"<{len(those) * 3}I", *[q for t in those for q in t]), "SCALAR", len(those) * 3, 5125)})
        assert post and away, f"{m['name']}: no leaf beside the post"; return [{"name": m["name"], "primitives": post}, {"name": m["name"] + "Leaf", "primitives": away}]
    SIGNS = {"Next": (.02, .88, .72, .98), "Front": (.02, .74, .62, .86)}; TV = (.52, .42, .98, .72)
    def signs(m):
        """The signs of a car that change, each as a piece of its own with the whole picture on it: over the doors and on the nose. (Where they lie on the picture of the screens: LIT in metro-train/signs.py.)"""
        out, rest = [], []
        for p in m["primitives"]:
            if info["materials"][p["material"]]["name"].split("_")[-1] != "Screen": rest.append(p); continue
            a, i = info["accessors"][p["attributes"]["TEXCOORD_0"]], info["accessors"][p["indices"]]; ab, ib = info["bufferViews"][a["bufferView"]], info["bufferViews"][i["bufferView"]]; assert a["componentType"] == 5126
            at, step = ab.get("byteOffset", 0) + a.get("byteOffset", 0), ab.get("byteStride", 8); uv = [struct.unpack_from("<2f", data, at + k * step) for k in range(a["count"])]; form = {5121: "B", 5123: "H", 5125: "I"}[i["componentType"]]
            n = struct.unpack_from(f"<{i['count']}{form}", data, ib.get("byteOffset", 0) + i.get("byteOffset", 0)); three = [n[k:k + 3] for k in range(0, len(n), 3)]
            on = lambda q, b: b[0] - .004 < uv[q][0] < b[2] + .004 and b[1] - .004 < 1 - uv[q][1] < b[3] + .004
            for name, b in SIGNS.items():
                mine = [t for t in three if all(on(q, b) for q in t)]; three = [t for t in three if not all(on(q, b) for q in t)]
                if not mine: continue
                own = add(struct.pack(f"<{2 * len(uv)}f", *[x for u, v in uv for x in ((u - b[0]) / (b[2] - b[0]), 1 - (1 - v - b[1]) / (b[3] - b[1]))]), "VEC2", len(uv), 5126)
                out.append({"name": m["name"] + name, "primitives": [{**p, "attributes": {**p["attributes"], "TEXCOORD_0": own}, "indices": add(struct.pack(f"<{len(mine) * 3}I", *[q for t in mine for q in t]), "SCALAR", len(mine) * 3, 5125)}]})
            # The words on top of the map by the doors name one station for ever: the map alone stays.
            low = add(struct.pack(f"<{2 * len(uv)}f", *[x for k, (u, v) in enumerate(uv) for x in (u, 1 - (TV[1] + (1 - v - TV[1]) * .78) if on(k, TV) else v)]), "VEC2", len(uv), 5126)
            rest.append({**p, "attributes": {**p["attributes"], "TEXCOORD_0": low}, "indices": add(struct.pack(f"<{len(three) * 3}I", *[q for t in three for q in t]), "SCALAR", len(three) * 3, 5125)})
        return [{"name": m["name"], "primitives": rest}] + out
    if file == "MetroTrain": info["meshes"] = [one for m in info["meshes"] for one in (signs(m) if m["name"] in ("HeadCar", "MiddleCar") else [m])]; have = {m["name"] for m in info["meshes"]}; assert {"HeadCarNext", "HeadCarFront", "MiddleCarNext"} <= have, "a sign of the train is missing"
    for m in [one for m in info["meshes"] for one in (leaf(m, parts[m["name"]]["leaf"]) if "leaf" in parts.get(m["name"], {}) else [m])]:
        solid = [p for p in m["primitives"] if p["material"] not in clear]; glass = [p for p in m["primitives"] if p["material"] in clear]
        if glass and not solid: solid, glass = glass, []
        meshes.append({"name": m["name"], "primitives": solid})
        if glass: meshes.append({"name": m["name"] + "Glass", "primitives": glass})
        for k, c in enumerate(bodies(m["name"])):
            v = [[x, z, -y] for x, y, z in c]; flat = [q for p in v for q in p]
            a = add(struct.pack("<24f", *flat), "VEC3", 8, 5126, min=[min(p[i] for p in v) for i in range(3)], max=[max(p[i] for p in v) for i in range(3)]); i = add(struct.pack("<36H", *[q for t in SIDES for q in t]), "SCALAR", 36, 5123)
            extra.append({"name": f"UCX_{m['name']}_{k:02}", "primitives": [{"attributes": {"POSITION": a}, "indices": i, "material": 0}]})
    for k, i in enumerate(info.get("images", [])): i["name"] = f"T_{file}_{k}"
    for m in info["materials"]: m["name"] = f"{file}_{m['name']}"
    info["meshes"] = meshes + extra; info["nodes"] = [{"name": m["name"], "mesh": k} for k, m in enumerate(info["meshes"])]; info["scenes"] = [{"nodes": list(range(len(info["nodes"])))}]
    write(os.path.join(work, file + ".glb"), info, bytes(data)); return info, [m["name"] for m in meshes]
os.makedirs(work, exist_ok=True)
files = {os.path.basename(p)[:-4]: p for p in sorted(glob.glob(os.path.join(src, "glb", "*.glb"))) + [os.path.join(src, "Own.glb")] if ".new." not in p}
taken = {f: take_apart(p, f) for f, p in files.items()}; names = [n for _, t in taken.values() for n in t]
missing = [n for n in parts if n not in names]; assert not missing, f"in metro.json but in no file: {missing[:9]}"
print("METRO files:", ", ".join(f"{f} {len(t[1])}" for f, t in taken.items()))
def plain(name, rgb):
    row = b"\0" + bytes(rgb) * 4; chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    with open(os.path.join(work, name + ".png"), "wb") as f: f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 4, 4, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(row * 4)) + chunk(b"IEND", b""))
plain("T_White", (255, 255, 255)); plain("T_Full", (255, 255, 255)); plain("T_Even", (128, 128, 255))
if "--apart" in sys.argv: sys.exit()

import unreal as ue
lib, e, P, S, C = ue.EditorAssetLibrary, ue.MaterialEditingLibrary, ue.MaterialProperty, ue.MaterialSamplerType, ue.TextureCompressionSettings; tools = ue.AssetToolsHelpers.get_asset_tools()
if lib.does_directory_exist(top): lib.delete_directory(top)
def bring_in(path, to, solid=True):
    t = ue.AssetImportTask(); t.filename = path; t.destination_path = to; t.automated = True; t.replace_existing = True; t.save = False
    if path.endswith(".glb"):
        p = ue.InterchangeGenericAssetsPipeline(); p.mesh_pipeline.set_editor_property("build_nanite", False); p.mesh_pipeline.set_editor_property("collision", solid)
        p.common_meshes_properties.set_editor_property("recompute_normals", False); p.common_meshes_properties.set_editor_property("use_full_precision_u_vs", True); p.material_pipeline.set_editor_property("import_materials", False); p.material_pipeline.texture_pipeline.set_editor_property("allow_non_power_of_two", True)
        o = ue.InterchangePipelineStackOverride(); o.add_pipeline(p); t.options = o
    tools.import_asset_tasks([t]); return [ue.load_asset(str(x)) for x in t.imported_object_paths]
def packed(x, kind):
    x.set_editor_property("power_of_two_mode", ue.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO); x.set_editor_property("compression_settings", {"colour": C.TC_DEFAULT, "pack": C.TC_MASKS, "normal": C.TC_NORMALMAP}[kind]); x.set_editor_property("srgb", kind == "colour"); x.set_editor_property("virtual_texture_streaming", False); lib.save_loaded_asset(x); return x
base = {k: packed(bring_in(os.path.join(work, f"T_{n}.png"), top + "/Paint")[0], k) for k, n in (("colour", "White"), ("pack", "Full"), ("normal", "Even"))}
KIND = {"colour": S.SAMPLERTYPE_COLOR, "pack": S.SAMPLERTYPE_MASKS, "normal": S.SAMPLERTYPE_NORMAL}
# The pictures were made for one lamp in a studio, there a floor may be as smooth as a mirror. In a hall with a hundred lamps the maker found it too shiny (28 Dec 2026). So all is at least this
# rough, and the rest of the way to chalk goes by the picture. On photos of the real stations the walls are nearly matt, the floors have a broad soft shine, and only bare metal and glass are bright.
CALM = {"Granite": .33, "Floor": .33, "Metal": 0, "Steel": 0, "Gold": .12, "Bronze": 0, "Glass": 0, "Frost": .3, "Screen": .1, "Signs": .2, "Lamp": 0, "Glaze": .3, "Paint": .46, "Plastic": .4, "Seat": .4}
def calm_of(kind): return CALM.get(kind, .4)
def paint(name, clear):
    """The one paint: picture times the colour in the corners, how rough and how much metal from a second picture, dents from a third, light from a fourth."""
    m = tools.create_asset(name, top + "/Paint", ue.Material, ue.MaterialFactoryNew()); ok = []
    def node(kind, **v):
        n = e.create_material_expression(m, kind, 0, 0)
        for k, x in v.items(): n.set_editor_property(k, x)
        return n
    def times(a, ao, b, bo=""): n = node(ue.MaterialExpressionMultiply); ok.append(e.connect_material_expressions(a, ao, n, "A")); ok.append(e.connect_material_expressions(b, bo, n, "B")); return n
    wire = lambda n, o, p: ok.append(e.connect_material_property(n, o, p)); num = lambda n, v: node(ue.MaterialExpressionScalarParameter, parameter_name=n, default_value=v); vec = lambda n: node(ue.MaterialExpressionVectorParameter, parameter_name=n, default_value=ue.LinearColor(1, 1, 1, 1))
    look = lambda n, k: node(ue.MaterialExpressionTextureSampleParameter2D, parameter_name=n, texture=base[k], sampler_type=KIND[k])
    rgb = node(ue.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False); ok.append(e.connect_material_expressions(node(ue.MaterialExpressionVertexColor), "", rgb, ""))
    colour = times(times(look("Colour", "colour"), "RGB", rgb), "", vec("Tint")); wire(colour, "", P.MP_BASE_COLOR); pack = look("Pack", "pack"); rough = times(pack, "G", num("Rough", 1)); calm = node(ue.MaterialExpressionLinearInterpolate, const_b=1.0); ok.append(e.connect_material_expressions(num("Calm", 0), "", calm, "A")); ok.append(e.connect_material_expressions(rough, "", calm, "Alpha")); wire(calm, "", P.MP_ROUGHNESS); wire(times(pack, "B", num("Metal", 0)), "", P.MP_METALLIC)
    if clear: m.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("translucency_lighting_mode", ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); m.set_editor_property("two_sided", True); wire(num("See", .2), "", P.MP_OPACITY)
    else:
        wire(look("Dents", "normal"), "RGB", P.MP_NORMAL); wire(times(times(times(look("Shine", "colour"), "RGB", rgb), "", vec("Light")), "", num("Glow", 0)), "", P.MP_EMISSIVE_COLOR); m.set_editor_property("used_with_nanite", True)
    m.set_editor_property("used_with_instanced_static_meshes", True); assert all(ok), f"{name}: a wire did not connect"; e.recompile_material(m); lib.save_loaded_asset(m); return m
def sign():
    """The signs of the train: one cell of the picture with all stations. Which one: BakuMetroTrain.cpp."""
    m = tools.create_asset("M_MetroSign", top + "/Paint", ue.Material, ue.MaterialFactoryNew()); ok = []; node = lambda kind, **v: (lambda n: [n.set_editor_property(k, x) for k, x in v.items()] and n or n)(e.create_material_expression(m, kind, 0, 0))
    def join(kind, a, b): n = node(kind); ok.append(e.connect_material_expressions(a, "", n, "A")); ok.append(e.connect_material_expressions(b, "", n, "B")); return n
    def two(name): n = node(ue.MaterialExpressionComponentMask, r=True, g=True, b=False, a=False); ok.append(e.connect_material_expressions(node(ue.MaterialExpressionVectorParameter, parameter_name=name, default_value=ue.LinearColor(0, 0, 1, 1) if name == "At" else ue.LinearColor(1, 1, 1, 1)), "", n, "")); return n
    all_ = packed(bring_in(os.path.join(src, "signs.png"), top + "/Paint")[0], "colour"); at = join(ue.MaterialExpressionAdd, join(ue.MaterialExpressionMultiply, node(ue.MaterialExpressionTextureCoordinate), two("Size")), two("At"))
    see = node(ue.MaterialExpressionTextureSample, texture=all_, sampler_type=KIND["colour"]); ok.append(e.connect_material_expressions(at, "", see, "UVs")); glow = join(ue.MaterialExpressionMultiply, see, node(ue.MaterialExpressionScalarParameter, parameter_name="Glow", default_value=GLOW.get("Screen", 1.0)))
    m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT); ok.append(e.connect_material_property(glow, "", P.MP_EMISSIVE_COLOR)); assert all(ok), "M_MetroSign: a wire did not connect"; e.recompile_material(m); lib.save_loaded_asset(m)
sign()
solid, clear = paint("M_Metro", False), paint("M_MetroGlass", True); made, count, touch = {}, 0, 0
import time
for file, (info, own) in taken.items():
    print("METRO brings in", file, time.strftime("%H:%M:%S"))
    got = bring_in(os.path.join(work, file + ".glb"), f"{top}/{file}"); pictures = {x.get_name(): x for x in got if isinstance(x, ue.Texture2D)}; shapes = [x for x in got if isinstance(x, ue.StaticMesh)]
    lost = set(own) - {x.get_name() for x in shapes}; assert not lost, f"{file}: did not come in: {sorted(lost)[:9]}"
    known = {}
    for g in info["materials"]:
        how = g.get("pbrMetallicRoughness", {}); kind = g["name"].split("_", 1)[1]; i = tools.create_asset("MI_" + g["name"], f"{top}/{file}", ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); see = g.get("alphaMode") == "BLEND"; e.set_material_instance_parent(i, clear if see else solid)
        c = how.get("baseColorFactor", [1, 1, 1, 1]); e.set_material_instance_vector_parameter_value(i, "Tint", ue.LinearColor(*c[:3], 1)); e.set_material_instance_scalar_parameter_value(i, "Rough", how.get("roughnessFactor", 1)); e.set_material_instance_scalar_parameter_value(i, "Calm", 0 if see else calm_of(kind)); e.set_material_instance_scalar_parameter_value(i, "Metal", how.get("metallicFactor", 1))
        if see: e.set_material_instance_scalar_parameter_value(i, "See", c[3])
        def lay(slot, which, k):
            if which: e.set_material_instance_texture_parameter_value(i, slot, packed(pictures[info["images"][info["textures"][which["index"]]["source"]]["name"]], k))
        lay("Colour", how.get("baseColorTexture"), "colour"); lay("Pack", how.get("metallicRoughnessTexture"), "pack"); lay("Dents", g.get("normalTexture"), "normal")
        if "emissiveFactor" in g and any(g["emissiveFactor"]): lay("Shine", g.get("emissiveTexture"), "colour"); e.set_material_instance_vector_parameter_value(i, "Light", ue.LinearColor(*g["emissiveFactor"], 1)); e.set_material_instance_scalar_parameter_value(i, "Glow", GLOW.get(kind, 1.0))
        # The own shapes bring no pictures: they take the paint of the shared pieces.
        if file == "Own" and kind in made: i = made[kind]
        if file == "Metro": made[kind] = i
        e.update_material_instance(i) if file != "Own" else None; lib.save_loaded_asset(i); known[g["name"]] = i
    for x in shapes:
        slots = list(x.get_editor_property("static_materials"))
        for s in slots: s.set_editor_property("material_interface", known[str(s.get_editor_property("material_slot_name"))])
        x.set_editor_property("static_materials", slots)
        if not x.get_name().endswith(("Glass", "Next", "Front")): n = x.get_editor_property("nanite_settings").copy(); n.set_editor_property("enabled", True); x.set_editor_property("nanite_settings", n)
        want = len(bodies(x.get_name()))
        # A piece without a list of bodies gets one from Unreal, a rough one: it goes.
        body = x.get_editor_property("body_setup")
        if not want and body: body.set_editor_property("agg_geom", ue.KAggregateGeom())
        have = len(body.get_editor_property("agg_geom").get_editor_property("convex_elems")) if body else 0
        assert have == want, f"{x.get_name()}: {have} bodies to bump into, {want} in the list"; touch += have; count += 1
        lib.save_loaded_asset(x); assert lib.rename_asset(x.get_path_name().split(".")[0], f"{top}/{x.get_name()}"), f"{x.get_name()} could not be moved"
text = f"METRO PIECES OK: {count} shapes, {touch} bodies to bump into, {sum(len(i['materials']) for i, _ in taken.values())} paints"
lib.save_directory(top); open(os.environ["METRO_ANSWER"], "w").write(text + "\n"); print(text)
