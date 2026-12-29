# Runs inside Unreal: brings in the motorcycle, a Voge 525DSX (BIKE = the folder with Voge525DSX.glb and Voge525DSXHit.glb), to /Game/Bike. Ends with BIKE OK.
# Every part that moves is a shape of its own with its hinge at zero, nose along +Y as Unreal reads such a file. The game turns the parts (BakuBikeBody.cpp).
import json, os, struct, sys
src, top = os.environ["BIKE"], "/Game/Bike"; work = os.environ.get("BIKE_WORK", os.path.join(src, "unreal"))

def read(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def write(path, info, data):
    data += b"\0" * (-len(data) % 4); info["buffers"] = [{"byteLength": len(data)}]; text = json.dumps(info).encode(); text += b" " * (-len(text) % 4)
    with open(path, "wb") as f: f.write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(text) + len(data), len(text), 0x4E4F534A) + text + struct.pack("<II", len(data), 0x004E4942) + data)
def take_apart():
    """The parts side by side at zero, no part hangs on another; what one sees through apart from what is solid, since fine shapes can't be see-through. The six pieces of the rough shape
    become what bumps of one shape: Unreal takes shapes called UCX_<name>_<number> for that."""
    os.makedirs(work, exist_ok=True); info, data = read(os.path.join(src, "Voge525DSX.glb")); clear = {k for k, m in enumerate(info["materials"]) if m.get("alphaMode") == "BLEND"}; meshes = []
    for m in info["meshes"]:
        for name, some in ((m["name"], [p for p in m["primitives"] if p["material"] not in clear]), (m["name"] + "Glass", [p for p in m["primitives"] if p["material"] in clear])):
            if some: meshes.append({"name": name, "primitives": some})
    # A picture and a part of the same name would get in each other's way.
    for i in info["images"]: i["name"] = "T_" + i["name"]
    info["meshes"] = meshes; info["nodes"] = [{"name": m["name"], "mesh": k} for k, m in enumerate(meshes)]; info["scenes"] = [{"nodes": list(range(len(meshes)))}]; write(os.path.join(work, "Bike.glb"), info, data)
    hit, data = read(os.path.join(src, "Voge525DSXHit.glb")); pieces = hit["meshes"]
    hit["meshes"] = [{"name": "Rough", "primitives": [p for m in pieces for p in m["primitives"]]}] + [{"name": f"UCX_Rough_{k:02}", "primitives": m["primitives"]} for k, m in enumerate(pieces)]
    hit["nodes"] = [{"name": m["name"], "mesh": k} for k, m in enumerate(hit["meshes"])]; hit["scenes"] = [{"nodes": list(range(len(hit["nodes"])))}]; write(os.path.join(work, "Rough.glb"), hit, data)
    return info, len(pieces)
info, pieces = take_apart(); print("BIKE parts:", " ".join(m["name"] for m in info["meshes"]), "and", pieces, "rough pieces")
if "--apart" in sys.argv: sys.exit()

import unreal as ue
lib, e, P, S, T = ue.EditorAssetLibrary, ue.MaterialEditingLibrary, ue.MaterialProperty, ue.MaterialSamplerType, ue.TextureCompressionSettings; tools = ue.AssetToolsHelpers.get_asset_tools()
if lib.does_directory_exist(top): lib.delete_directory(top)
def bring_in(name, solid):
    t = ue.AssetImportTask(); t.filename = os.path.join(work, name + ".glb"); t.destination_path = f"{top}/{name}"; t.automated = True; t.replace_existing = True; t.save = False
    p = ue.InterchangeGenericAssetsPipeline(); p.mesh_pipeline.set_editor_property("build_nanite", False); p.mesh_pipeline.set_editor_property("collision", solid)
    p.common_meshes_properties.set_editor_property("recompute_normals", False); p.common_meshes_properties.set_editor_property("use_full_precision_u_vs", True); p.material_pipeline.set_editor_property("import_materials", False); p.material_pipeline.texture_pipeline.set_editor_property("allow_non_power_of_two", True)
    how = ue.InterchangePipelineStackOverride(); how.add_pipeline(p); t.options = how; tools.import_asset_tasks([t])
    return [lib.load_asset(a) for a in lib.list_assets(f"{top}/{name}", recursive=True)]
things = bring_in("Bike", False); shapes = {x.get_name(): x for x in things if isinstance(x, ue.StaticMesh)}; pictures = {x.get_name(): x for x in things if isinstance(x, ue.Texture2D)}
missing = [m["name"] for m in info["meshes"] if m["name"] not in shapes]; assert not missing, f"these parts did not come in: {missing}, there are {sorted(shapes)}"
rough = [x for x in bring_in("Rough", True) if isinstance(x, ue.StaticMesh) and x.get_name() == "Rough"]; assert rough, "the rough shape did not come in"
solid = rough[0].get_editor_property("body_setup").get_editor_property("agg_geom"); count = len(solid.get_editor_property("convex_elems")); assert count == pieces, f"{count} rough pieces came in, not {pieces}"

# What shines: which of the game's numbers lights it (0 the lamps, 1 the brake) and how strong.
SHINES = {"DayLight": (0, 9.0), "LowBeam": (0, 22.0), "TailLight": (0, 2.5), "PlateLight": (0, 1.5), "InstrumentScreen": (0, 1.2), "BrakeLight": (1, 11.0)}
made = {}
for g in info["materials"]:
    name, how, clear = g["name"], g.get("pbrMetallicRoughness", {}), g.get("alphaMode") == "BLEND"; links = []
    m = tools.create_asset("M_" + name, top + "/Paint", ue.Material, ue.MaterialFactoryNew())
    def node(cls, **props):
        n = e.create_material_expression(m, cls)
        for k, v in props.items(): n.set_editor_property(k, v)
        return n
    def number(v): return node(ue.MaterialExpressionConstant, r=float(v))
    def rgb(v): return node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(*v[:3], 1))
    def join(a, out, b, to): links.append(e.connect_material_expressions(a, out, b, to))
    def wire(a, out, to): links.append(e.connect_material_property(a, out, to))
    def both(cls, a, out, b, more=""):
        n = node(cls); join(a, out, n, "A"); join(b, more, n, "B"); return n
    def times(*a): return both(ue.MaterialExpressionMultiply, *a)
    def told(k, first=0.0): return node(ue.MaterialExpressionScalarParameter, parameter_name=f"Told{k}", default_value=first, use_custom_primitive_data=True, primitive_data_index=k)
    def picture(which, kind, squeeze):
        x = pictures[info["images"][info["textures"][which["index"]]["source"]]["name"]]
        # The kind of packing first: as long as Unreal takes a picture for a normal map, srgb jumps back to off.
        x.set_editor_property("power_of_two_mode", ue.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO); x.set_editor_property("compression_settings", squeeze); x.set_editor_property("srgb", kind == S.SAMPLERTYPE_COLOR); x.set_editor_property("virtual_texture_streaming", False); lib.save_loaded_asset(x)
        n = node(ue.MaterialExpressionTextureSample, texture=x, sampler_type=kind)
        if name == "ChainRun":
            # The chain runs: the game says how far.
            u = node(ue.MaterialExpressionTextureCoordinate); shift = node(ue.MaterialExpressionAppendVector); join(told(2), "", shift, "A"); join(number(0), "", shift, "B"); join(both(ue.MaterialExpressionAdd, u, "", shift), "", n, "UVs")
        return n
    colour = rgb(how.get("baseColorFactor", [1, 1, 1, 1]))
    if "baseColorTexture" in how: colour = times(picture(how["baseColorTexture"], S.SAMPLERTYPE_COLOR, T.TC_DEFAULT), "RGB", colour)
    wire(colour, "", P.MP_BASE_COLOR); r, k = how.get("roughnessFactor", 1), how.get("metallicFactor", 1)
    if "metallicRoughnessTexture" in how: x = picture(how["metallicRoughnessTexture"], S.SAMPLERTYPE_MASKS, T.TC_MASKS); wire(times(x, "G", number(r)), "", P.MP_ROUGHNESS); wire(times(x, "B", number(k)), "", P.MP_METALLIC)
    else: wire(number(r), "", P.MP_ROUGHNESS); wire(number(k), "", P.MP_METALLIC)
    if "normalTexture" in g: wire(picture(g["normalTexture"], S.SAMPLERTYPE_NORMAL, T.TC_NORMALMAP), "RGB", P.MP_NORMAL)
    if name in SHINES:
        which, strong = SHINES[name]; light = rgb([v * strong for v in how.get("baseColorFactor", [1, 1, 1])])
        if "emissiveTexture" in g: light = times(picture(g["emissiveTexture"], S.SAMPLERTYPE_COLOR, T.TC_DEFAULT), "RGB", number(strong))
        wire(times(light, "", told(which)), "", P.MP_EMISSIVE_COLOR)
    coat = g.get("extensions", {}).get("KHR_materials_clearcoat")
    # How thick and how smooth the coat is cannot be set from here; Unreal's own is a full one, a little rough (1 and 0.1).
    if coat: m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_CLEAR_COAT)
    if clear:
        m.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("translucency_lighting_mode", ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); wire(number(how["baseColorFactor"][3]), "", P.MP_OPACITY)
    else: m.set_editor_property("used_with_nanite", True)
    m.set_editor_property("two_sided", bool(g.get("doubleSided"))); assert all(links), f"paint {name}: a wire did not connect"; e.recompile_material(m); lib.save_loaded_asset(m); made[name] = m
for name, x in shapes.items():
    slots = list(x.get_editor_property("static_materials"))
    for s in slots: s.set_editor_property("material_interface", made[str(s.get_editor_property("material_slot_name"))])
    x.set_editor_property("static_materials", slots)
    if not name.endswith("Glass"): n = x.get_editor_property("nanite_settings").copy(); n.set_editor_property("enabled", True); x.set_editor_property("nanite_settings", n)
    lib.save_loaded_asset(x)
lib.save_loaded_asset(rough[0])
# One place for all: /Game/Bike/<part>.
for x in list(shapes.values()) + rough: assert lib.rename_asset(x.get_path_name().split(".")[0], f"{top}/{x.get_name()}"), f"{x.get_name()} could not be moved"
# The limbs of the rider, for falling: Unreal makes a capsule for every bone that is long enough.
limbs = "no rider"
if lib.does_asset_exist("/Game/Walking/Player"):
    his = ue.get_editor_subsystem(ue.SkeletalMeshEditorSubsystem).create_physics_asset(lib.load_asset("/Game/Walking/Player"), False); assert his, "no limbs came out"
    assert lib.rename_asset(his.get_path_name().split(".")[0], top + "/PA_Rider"); lib.save_asset(top + "/PA_Rider", only_if_is_dirty=False); limbs = "a rider"
size = shapes["Body"].get_bounds().box_extent; answer = f"BIKE OK, {len(shapes)} parts, {len(made)} paints, {count} rough pieces, the body {size.y * 2:.0f} cm long and {size.x * 2:.0f} wide, {limbs}"
ue.log(answer); open(os.environ["BIKE_ANSWER"], "w").write(answer + "\n")
