"""Brings the pieces things break into (art/pieces/*.glb) into /Game/Pieces, and makes the paints of what flies about: splinters, leaves, sparks, glass. Run by tools/unreal-setup.zsh, or alone:
UnrealEditor-Cmd unreal/BakuDrive.uproject -run=pythonscript -script=tools/unreal_pieces.py"""
import glob, os
import unreal as ue
lib, e, P = ue.EditorAssetLibrary, ue.MaterialEditingLibrary, ue.MaterialProperty
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if lib.does_directory_exist("/Game/Pieces"): lib.delete_directory("/Game/Pieces")
tasks = []
for path in sorted(glob.glob(os.path.join(root, "art/pieces/*Pieces.glb"))):
    t = ue.AssetImportTask(); t.filename = path; t.destination_path = "/Game/Pieces/" + os.path.basename(path)[:-10]; t.automated = True; t.replace_existing = True; t.save = False; t.async_ = True
    plain = ue.InterchangeGenericAssetsPipeline()
    plain.mesh_pipeline.set_editor_property("build_nanite", False); plain.mesh_pipeline.set_editor_property("distance_field_resolution_scale", 0.0); plain.mesh_pipeline.set_editor_property("collision", False)
    plain.common_meshes_properties.set_editor_property("recompute_normals", False)   # our own are better, see unreal_city.py
    plain.material_pipeline.set_editor_property("import_materials", False)
    how = ue.InterchangePipelineStackOverride(); how.add_pipeline(plain); t.options = how; tasks.append(t)
ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
ue.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
shapes = [x for x in (lib.load_asset(a) for a in lib.list_assets("/Game/Pieces", recursive=True)) if isinstance(x, ue.StaticMesh)]
for x in shapes: lib.save_loaded_asset(x)
slots = sorted({str(s.get_editor_property("material_slot_name")) for x in shapes for s in x.get_editor_property("static_materials")})
ue.log("SLOTS " + " | ".join(slots))

def paint(name, wires, **props):
    """`wires`: for each property a few lines of shader code. The code knows UV, C (the colour of the copy) and K (a fourth number of the copy)."""
    path = "/Game/Pieces/" + name
    m = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/Pieces", ue.Material, ue.MaterialFactoryNew())
    for a, b in props.items(): m.set_editor_property(a, b)
    e.set_material_usage(m, ue.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    uv = e.create_material_expression(m, ue.MaterialExpressionTextureCoordinate); c = e.create_material_expression(m, ue.MaterialExpressionPerInstanceCustomData3Vector); k = e.create_material_expression(m, ue.MaterialExpressionPerInstanceCustomData); k.set_editor_property("data_index", 3)
    ok = []
    for prop, (kind, code) in wires.items():
        x = e.create_material_expression(m, ue.MaterialExpressionCustom); x.set_editor_property("output_type", kind); x.set_editor_property("code", code)
        inputs = []
        for pin in ("UV", "C", "K"): one = ue.CustomInput(); one.set_editor_property("input_name", pin); inputs.append(one)
        x.set_editor_property("inputs", inputs)
        ok += [e.connect_material_expressions(node, "", x, pin) for node, pin in ((uv, "UV"), (c, "C"), (k, "K"))] + [e.connect_material_property(x, "", prop)]
    e.recompile_material(m)
    if not all(ok): raise RuntimeError(f"{name}: a line did not hold {ok}")
    lib.save_asset(path)
ONE, THREE = ue.CustomMaterialOutputType.CMOT_FLOAT1, ue.CustomMaterialOutputType.CMOT_FLOAT3
paint("M_BitChip", {P.MP_BASE_COLOR: (THREE, "return C * (.75 + .5 * frac(sin(dot(floor(UV * float2(3, 9)), float2(12.98, 78.2))) * 43758.5));"), P.MP_ROUGHNESS: (ONE, "return .85;")})
paint("M_BitLeaf", {P.MP_BASE_COLOR: (THREE, "return C * (.8 + .4 * UV.y);"), P.MP_ROUGHNESS: (ONE, "return .7;"),
    # A pointed oval with a stalk.
    P.MP_OPACITY_MASK: (ONE, "float2 p = UV * 2 - 1; float w = .52 * (1 - p.y * p.y) * (1 - .25 * p.y); return abs(p.x) < w || (abs(p.x) < .04 && p.y > .6) ? 1 : 0;")}, blend_mode=ue.BlendMode.BLEND_MASKED, two_sided=True)
paint("M_BitSpark", {P.MP_EMISSIVE_COLOR: (THREE, "return C * K * 60;")}, shading_model=ue.MaterialShadingModel.MSM_UNLIT)
paint("M_BitGlass", {P.MP_BASE_COLOR: (THREE, "return C;"), P.MP_ROUGHNESS: (ONE, "return .06;"), P.MP_METALLIC: (ONE, "return .7;"),
    # A splinter with three corners, another one for each copy.
    P.MP_OPACITY_MASK: (ONE, "float2 p = UV; float a = .15 + .7 * K; return p.y < 1 - abs(p.x - a) / max(p.x < a ? a : 1 - a, .05) ? 1 : 0;")}, blend_mode=ue.BlendMode.BLEND_MASKED, two_sided=True)
# His father's car on the ways he drove (BakuRuns): there and not there. Every second dot of the picture is left out, another one each time, and the edges shine.
paint("M_Remembered", {P.MP_BASE_COLOR: (THREE, "return float3(.86, .82, .70);"), P.MP_ROUGHNESS: (ONE, "return .9;"),
    P.MP_EMISSIVE_COLOR: (THREE, "float f = 1 - saturate(dot(normalize(Parameters.TangentToWorld[2]), Parameters.CameraVector)); return float3(1, .84, .55) * (.04 + .5 * f * f) * ResolvedView.OneOverPreExposure;"),
    P.MP_OPACITY_MASK: (ONE, "float2 p = Parameters.SvPosition.xy + 5.588238 * ResolvedView.StateFrameIndexMod8; return frac(52.9829189 * frac(dot(p, float2(.06711056, .00583715)))) < .45 ? 1 : 0;")}, blend_mode=ue.BlendMode.BLEND_MASKED)
e.set_material_usage(ue.load_asset("/Game/Pieces/M_Remembered"), ue.MaterialUsage.MATUSAGE_NANITE); lib.save_asset("/Game/Pieces/M_Remembered")
ue.log(f"PIECES OK, {len(shapes)} shapes")
