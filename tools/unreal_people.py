# Runs inside Unreal: brings in the people that art/people/people.py made (PEOPLE = its folder), one shape and one walk picture each, to /Game/People. Ends with PEOPLE OK.
import json, os
import unreal as ue
src, top = os.environ["PEOPLE"], "/Game/People"; lib, e, P = ue.EditorAssetLibrary, ue.MaterialEditingLibrary, ue.MaterialProperty
info = json.load(open(os.path.join(src, "people.json")))["people"]; tools = ue.AssetToolsHelpers.get_asset_tools()
if lib.does_directory_exist(top): lib.delete_directory(top)

def bring_in(path, name):
    t = ue.AssetImportTask(); t.filename = path; t.destination_path = top; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    # A walk picture is as wide as the body has points, no power of two. Points and columns need exact numbers.
    plain = ue.InterchangeGenericAssetsPipeline(); plain.material_pipeline.texture_pipeline.set_editor_property("allow_non_power_of_two", True)
    plain.mesh_pipeline.set_editor_property("build_nanite", False); plain.mesh_pipeline.set_editor_property("collision", False); plain.common_meshes_properties.set_editor_property("use_full_precision_u_vs", True)
    how = ue.InterchangePipelineStackOverride(); how.add_pipeline(plain); t.options = how
    tools.import_asset_tasks([t]); came = [x.split(".")[0] for x in t.get_editor_property("imported_object_paths")]
    # With settings of our own Unreal names a picture after its file.
    if len(came) == 1 and came[0] != f"{top}/{name}": lib.rename_asset(came[0], f"{top}/{name}")
    return lib.load_asset(f"{top}/{name}") if lib.does_asset_exist(f"{top}/{name}") else None
def picture(path, name, squeeze, srgb):
    x = bring_in(path, name); assert isinstance(x, ue.Texture2D), f"no picture from {path}"
    x.set_editor_property("compression_settings", squeeze); x.set_editor_property("srgb", srgb); x.set_editor_property("virtual_texture_streaming", False)
    return x
T = ue.TextureCompressionSettings
faces = picture(os.path.join(src, "Faces.png"), "T_Faces", T.TC_DEFAULT, True); moves = {}
for one in info:
    x = moves[one["name"]] = picture(os.path.join(src, f"Moves_{one['name']}.exr"), "T_" + one["name"], T.TC_HDR, False)
    # Every dot is one point of the body: no blending, no smaller copies, never away.
    x.set_editor_property("filter", ue.TextureFilter.TF_NEAREST); x.set_editor_property("mip_gen_settings", ue.TextureMipGenSettings.TMGS_NO_MIPMAPS); x.set_editor_property("never_stream", True)
    x.set_editor_property("power_of_two_mode", ue.TexturePowerOfTwoSetting.NONE); lib.save_loaded_asset(x)
lib.save_loaded_asset(faces)

# --- The paint. A copy carries: row now, row before, how much of now, and its own number between 0 and 1.
m = tools.create_asset("M_People", top, ue.Material, ue.MaterialFactoryNew()); wires = []
def node(cls, **props):
    n = e.create_material_expression(m, cls)
    for k, v in props.items(): n.set_editor_property(k, v)
    return n
def code(text, kind, pins):
    names = []
    for letter in pins: k = ue.CustomInput(); k.set_editor_property("input_name", letter); names.append(k)
    n = node(ue.MaterialExpressionCustom, output_type=kind, inputs=names, code=text)
    for letter, (a, out) in pins.items(): wires.append(e.connect_material_expressions(a, out, n, letter))
    return n
def to_world(n):
    t = node(ue.MaterialExpressionTransform, transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    wires.append(e.connect_material_expressions(n, "", t, "")); return t
V3, V1 = ue.CustomMaterialOutputType.CMOT_FLOAT3, ue.CustomMaterialOutputType.CMOT_FLOAT1
own = [node(ue.MaterialExpressionPerInstanceCustomData, data_index=i, const_default_value=v) for i, v in enumerate((0., 0., 1., .5))]
column = node(ue.MaterialExpressionTextureCoordinate, coordinate_index=1); first = next(iter(moves.values()))
table = node(ue.MaterialExpressionTextureObjectParameter, parameter_name="Moves", texture=first, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
pins = dict(M=(table, ""), U=(column, ""), A=(own[0], ""), B=(own[1], ""), K=(own[2], ""))
READ = """uint w, h; M.GetDimensions(w, h); int x = clamp((int)(U.x * w), 0, (int)w - 1); int o = %s; int a = (int)floor(A), b = (int)floor(B);
float3 now = lerp(M.Load(int3(x, a + o, 0)).xyz, M.Load(int3(x, a + 1 + o, 0)).xyz, frac(A)); float3 was = lerp(M.Load(int3(x, b + o, 0)).xyz, M.Load(int3(x, b + 1 + o, 0)).xyz, frac(B));
"""
walk = code(READ % "0" + "return lerp(was, now, K) - P;", V3, dict(pins, P=(node(ue.MaterialExpressionPreSkinnedPosition), "")))
wires.append(e.connect_material_property(to_world(walk), "", P.MP_WORLD_POSITION_OFFSET))
face = code(READ % "(int)h / 2" + "return normalize(lerp(was, now, K));", V3, pins); across = node(ue.MaterialExpressionVertexInterpolator)
wires.append(e.connect_material_expressions(to_world(face), "", across, "VS")); wires.append(e.connect_material_property(across, "PS", P.MP_NORMAL)); m.set_editor_property("tangent_space_normal", False)
pick = node(ue.MaterialExpressionVertexInterpolator); wires.append(e.connect_material_expressions(own[3], "", pick, "VS"))
paint = node(ue.MaterialExpressionVertexColor); skin = node(ue.MaterialExpressionTextureSample, texture=faces)
# Alpha .5: a shirt, 1: trousers. Those take a colour by the number of the copy, the painted colour is only their shade. The rest keeps its own.
TOPS = ("dcdad4", "17181b", "2b2d31", "1d2638", "6b6e73", "b39d7c", "4a4c38", "5a2028", "9fb0c4", "3d2a1e", "24403c", "7d3b2a"); LEGS = ("17181b", "33455f", "1d2638", "2b2d31", "6b6e73", "8a7a60")
def colour(h): return "float3(" + ", ".join(f"{((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92:.4f}" for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + ")"
base = code("float3 c = C * C; " + f"float3 tops[{len(TOPS)}] = {{ {', '.join(map(colour, TOPS))} }}; float3 legs[{len(LEGS)}] = {{ {', '.join(map(colour, LEGS))} }}; "
            f"float a = frac(D * 7.31), b = frac(D * 13.77 + .19); if (S > .25 && S < .75) c *= tops[(int)min(a * {len(TOPS)}, {len(TOPS) - 1})]; else if (S >= .75) c *= legs[(int)min(b * {len(LEGS)}, {len(LEGS) - 1})]; "
            "return c * F;", V3, dict(C=(paint, ""), S=(paint, "A"), D=(pick, "PS"), F=(skin, "RGB")))
wires.append(e.connect_material_property(base, "", P.MP_BASE_COLOR))
rough = node(ue.MaterialExpressionConstant, r=.78); wires.append(e.connect_material_property(rough, "", P.MP_ROUGHNESS)); shine = node(ue.MaterialExpressionConstant, r=.3); wires.append(e.connect_material_property(shine, "", P.MP_SPECULAR))
m.set_editor_property("used_with_instanced_static_meshes", True); m.set_editor_property("max_world_position_offset_displacement", 150.)
assert all(wires), f"wires that did not hold: {[i for i, x in enumerate(wires) if not x]}"
e.recompile_material(m); lib.save_loaded_asset(m)

# --- What they hold: its own colours, and where alpha is 0 one of a few by the number of the copy.
people = m; m = tools.create_asset("M_Held", top, ue.Material, ue.MaterialFactoryNew()); wires = []
own, paint = node(ue.MaterialExpressionPerInstanceCustomData, data_index=0, const_default_value=0.), node(ue.MaterialExpressionVertexColor); pick = node(ue.MaterialExpressionVertexInterpolator)
wires.append(e.connect_material_expressions(own, "", pick, "VS")); BAGS = ("e8e6e0", "a98a5c", "17181b", "b3262b", "2f5d3a", "d8d2c4")
base = code(f"float3 bags[{len(BAGS)}] = {{ {', '.join(map(colour, BAGS))} }}; return A > .5 ? C * C : bags[(int)min(D * {len(BAGS)}, {len(BAGS) - 1})];", V3, dict(C=(paint, ""), A=(paint, "A"), D=(pick, "PS")))
wires.append(e.connect_material_property(base, "", P.MP_BASE_COLOR)); rough = node(ue.MaterialExpressionConstant, r=.5); wires.append(e.connect_material_property(rough, "", P.MP_ROUGHNESS))
m.set_editor_property("used_with_instanced_static_meshes", True); m.set_editor_property("two_sided", True); assert all(wires), f"wires of M_Held that did not hold: {wires}"
e.recompile_material(m); lib.save_loaded_asset(m); things, m = m, people

# --- The figures.
bring_in(os.path.join(src, "People.glb"), "People"); shapes = {x.get_name(): x for x in map(lib.load_asset, lib.list_assets(top, recursive=True)) if isinstance(x, ue.StaticMesh)}; bad = []
sub = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
for one in info:
    name = one["name"]; s = shapes.get(name)
    if not s: bad.append(name); continue
    if s.get_path_name().split(".")[0] != f"{top}/{name}": lib.rename_asset(s.get_path_name(), f"{top}/{name}"); s = lib.load_asset(f"{top}/{name}")
    i = tools.create_asset("MI_" + name, top, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); e.set_material_instance_parent(i, m)
    e.set_material_instance_texture_parameter_value(i, "Moves", moves[name]); e.update_material_instance(i); lib.save_loaded_asset(i)
    for k in range(len(s.static_materials)): s.set_material(k, i)
    n = sub.get_nanite_settings(s); n.set_editor_property("enabled", False); sub.set_nanite_settings(s, n, False)
    b = sub.get_lod_build_settings(s, 0); b.set_editor_property("use_full_precision_u_vs", True); b.set_editor_property("recompute_normals", False); b.set_editor_property("generate_lightmap_u_vs", False); b.set_editor_property("distance_field_resolution_scale", 0.); sub.set_lod_build_settings(s, 0, b)
    size = s.get_bounding_box(); points = sub.get_number_verts(s, 0); ue.log(f"PEOPLE {name} {points} points, {[round(getattr(size.max, a) - getattr(size.min, a)) for a in 'xyz']} cm")
    lib.save_loaded_asset(s)
bring_in(os.path.join(src, "Held.glb"), "Held"); shapes.update({x.get_name(): x for x in map(lib.load_asset, lib.list_assets(top, recursive=True)) if isinstance(x, ue.StaticMesh)})
for name in ("Phone", "Cup", "Bag"):
    s = shapes.get(name)
    if not s: bad.append(name); continue
    if s.get_path_name().split(".")[0] != f"{top}/{name}": lib.rename_asset(s.get_path_name(), f"{top}/{name}"); s = lib.load_asset(f"{top}/{name}")
    for k in range(len(s.static_materials)): s.set_material(k, things)
    n = sub.get_nanite_settings(s); n.set_editor_property("enabled", False); sub.set_nanite_settings(s, n, False)
    size = s.get_bounding_box(); ue.log(f"PEOPLE {name} {[round(getattr(size.max, a) - getattr(size.min, a), 1) for a in 'xyz']} cm"); lib.save_loaded_asset(s)
open(os.environ["PEOPLE_ANSWER"], "w").write(f"not found: {bad}, there are {list(shapes)}\nPEOPLE FAILED\n" if bad else f"{len(info)} people\nPEOPLE OK\n")
