"""Makes the two paints of BakuTyres.cpp, black tyre marks and white smoke, in /Game/Tyres. Run by tools/unreal-setup.zsh, or alone:
UnrealEditor-Cmd unreal/BakuDrive.uproject -run=pythonscript -script=tools/unreal_tyres.py"""
import unreal as ue
lib, e = ue.EditorAssetLibrary, ue.MaterialEditingLibrary
NOISE = """struct F {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + 1), f.x), f.y); }
  float m(float2 p) { return n(p) * .55 + n(p * 2.1 + 7) * .3 + n(p * 4.3 + 3) * .15; }
} T;
"""
def paint(name, code, numbers, colour, rough):
    """Clear paint: the code gives how much one sees of it."""
    path = "/Game/Tyres/" + name
    if lib.does_asset_exist(path): lib.delete_asset(path)
    m = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/Tyres", ue.Material, ue.MaterialFactoryNew())
    m.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("translucency_lighting_mode", ue.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL if numbers > 1 else ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    e.set_material_usage(m, ue.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    x = e.create_material_expression(m, ue.MaterialExpressionCustom)
    x.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT1)
    x.set_editor_property("code", NOISE + code)
    pins = [("UV", e.create_material_expression(m, ue.MaterialExpressionTextureCoordinate))]
    for i in range(numbers):
        one = e.create_material_expression(m, ue.MaterialExpressionPerInstanceCustomData); one.set_editor_property("data_index", i); pins.append(("N%d" % i, one))
    inputs = []
    for pin, _ in pins: one = ue.CustomInput(); one.set_editor_property("input_name", pin); inputs.append(one)
    x.set_editor_property("inputs", inputs)
    ok = [e.connect_material_expressions(node, "", x, pin) for pin, node in pins]
    last = x
    if numbers > 1:
        # Smoke has no hard edge where it meets the road or the car.
        last = e.create_material_expression(m, ue.MaterialExpressionDepthFade); last.set_editor_property("fade_distance_default", 45.0); ok.append(e.connect_material_expressions(x, "", last, "Opacity"))
    ok.append(e.connect_material_property(last, "", ue.MaterialProperty.MP_OPACITY))
    c = e.create_material_expression(m, ue.MaterialExpressionConstant3Vector); c.set_editor_property("constant", ue.LinearColor(*colour, 1)); ok.append(e.connect_material_property(c, "", ue.MaterialProperty.MP_BASE_COLOR))
    r = e.create_material_expression(m, ue.MaterialExpressionConstant); r.set_editor_property("r", rough); ok.append(e.connect_material_property(r, "", ue.MaterialProperty.MP_ROUGHNESS))
    e.recompile_material(m)
    if not all(ok): raise RuntimeError(f"{name}: a line between two boxes did not hold: {ok}")
    lib.save_asset(path)
# A mark is a piece of road long and a tyre wide: dark in the two shoulders of the tyre, thin at its edges, a little uneven.
paint("M_TyreMark", """float a = abs(UV.y * 2 - 1);
float edge = smoothstep(1, .8, a), rib = .72 + .28 * smoothstep(.1, .6, a);
return N0 * .62 * edge * rib * (.7 + .45 * T.n(float2(UV.x * 3, UV.y * 11)));""", 1, (.012, .012, .013), .75)
paint("M_TyreSmoke", """float2 p = UV * 2 - 1; float far = length(p);
float n = T.m(UV * 3.2 + N1 * 23);
float body = saturate(1.05 - far - (1 - n) * .45);
return saturate(N0 * .85 * smoothstep(0, .5, body));""", 2, (.78, .78, .80), 1.0)
ue.log("TYRES OK")
