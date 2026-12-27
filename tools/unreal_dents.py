"""Soft copies of the car paints: metal that bends where the car was hit. Run inside Unreal after the city is in (tools/unreal_city.py does it), or by tools/unreal-night.zsh.
A car wears the soft copy from its first dent on (BakuDents.cpp), so the 110,000 parked cars pay nothing. Six dents of four numbers each come with the car: the place on
the skin (cm, in the frame of the shape), and packed in the fourth: depth in tenths of a cm times 32, the kind of thing it hit times 8, and the way into the car as an angle.
Answer in target/unreal-dents.txt."""
import hashlib, os
import unreal as ue
ROOT = os.environ["BAKU_ROOT"]; HOME = "/Game/Dents"
e, lib, P = ue.MaterialEditingLibrary, ue.EditorAssetLibrary, ue.MaterialProperty
FROM = {"Kit_": "/Game/City/Kits/Cars", "Own_": "/Game/Vehicles/SportsCar/Materials"}
FIRST, MOST = 12, 6
# The metal gives way evenly over its crush zone, and the sheet that is too long now stands up in one or two big folds with sharp ridges, smaller ones across them. Only the last
# hand's breadth is crinkled. (Until 27 Dec 2026 noise of 5 to 11 cm ran over all of it and the paint was blotched light and dark: a nose like torn meat.)
# Tried out in Blender on the red car: tools/dents_try.py, the same sum in Python.
BEND = """
struct Metal {
float h(float3 p) { p = frac(p * .3183099f + .1f) * 17.f; return frac(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n(float3 x) {
    float3 i = floor(x), f = frac(x); f = f * f * (3.f - 2.f * f);
    return lerp(lerp(lerp(h(i), h(i + float3(1, 0, 0)), f.x), lerp(h(i + float3(0, 1, 0)), h(i + float3(1, 1, 0)), f.x), f.y),
                lerp(lerp(h(i + float3(0, 0, 1)), h(i + float3(1, 0, 1)), f.x), lerp(h(i + float3(0, 1, 1)), h(i + float3(1, 1, 1)), f.x), f.y), f.z);
}
float3 one(float3 p, float3 a, float w) {
    if (w < 32.f) return 0;
    float k = floor(w / 32.f) * .1f, c = fmod(w, 32.f), wide = floor(c / 8.f), g = c - wide * 8.f;
    float3 v = float3(cos(g), sin(g), 0), r = p - a;
    float s = dot(r, v), q = r.y * v.x - r.x * v.y, far = wide < .5f ? 48.f : wide < 1.5f ? 100.f : 170.f, L = 2.3f * k + 26.f, b = s / L;
    float f = (1.f - smoothstep(far * .3f, far, abs(q))) * (1.f - smoothstep(50.f, 105.f, abs(r.z)));
    if (b > 1.12f || f <= 0.f) return 0;
    float slow = n(p / float3(52, 52, 70) + 3.7f) - .5f, mid = n(p / float3(21, 21, 30) + 9.1f) - .5f;
    float3 d = v * (k * (1.f + .55f * slow) * clamp(1.f - b, 0.f, 1.2f) * f);
    // Up on the hood and the boot, outwards on the wings.
    float up = clamp((p.z - 40.f) / 22.f, -.35f, 1.f), side = clamp(dot(p.xy, float2(-v.y, v.x)) / 70.f, -1.f, 1.f) * (1.f - .8f * saturate(up));
    float3 o = float3(-v.y * side, v.x * side, up);
    float t = frac((s + 34.f * slow + 9.f * mid + .16f * q) / (L * .56f) + .12f), ridge = t < .42f ? t / .42f : (1.f - t) / .58f; ridge = ridge < .5f ? ridge * .8f : .4f + (ridge - .5f) * 1.2f;
    float high = min(k, 38.f) * .56f * smoothstep(-.02f, .22f, b) * (1.f - smoothstep(.62f, 1.08f, b)) * f * (1.f + .9f * slow);
    float across = 1.f - abs(2.f * frac((q * .8f + s * .5f + 20.f * slow) / (26.f + .3f * k)) - 1.f);
    d += o * ((ridge - .28f) * high + (across - .5f) * high * .26f);
    float fine = min(k, 24.f) * .05f * saturate(1.f - b * 1.8f) * f;
    if (fine > .02f) d += (float3(n(p / 13.f + 11.f), n(p / 13.f + 53.f), n(p / 13.f + 97.f)) - .5f) * fine;
    return d;
}
float3 all(float3 p, float4 d0, float4 d1, float4 d2, float4 d3, float4 d4, float4 d5) {
    float3 x = one(p, d0.xyz, d0.w) + one(p, d1.xyz, d1.w) + one(p, d2.xyz, d2.w) + one(p, d3.xyz, d3.w) + one(p, d4.xyz, d4.w) + one(p, d5.xyz, d5.w);
    float l = length(x); return l > 55.f ? x * (55.f / l) : x;
}
} metal;
float4 d0 = float4(A0, B0), d1 = float4(A1, B1), d2 = float4(A2, B2), d3 = float4(A3, B3), d4 = float4(A4, B4), d5 = float4(A5, B5);
"""
# The wheels stay round: they turn, and the wing gives way over them. (F, B, R, I as in TURNS of tools/unreal_city.py; 0 for a car that never drove.)
WHEEL = "if (R > 0.f && abs(P.x) > I) { float a = P.y > (F + B) * .5f ? F : B; float2 w = float2(P.y - a, P.z - R); if (dot(w, w) < R * R * 1.03f) return 0; }\n"
MOVE = BEND + "%sreturn metal.all(P, d0, d1, d2, d3, d4, d5);"
# How the bent sheet looks at the light: the way out of the skin, carried along by the bend itself.
FACE = BEND + """
float3 o = metal.all(P, d0, d1, d2, d3, d4, d5); if (dot(o, o) < .01f) return N;
float3 x = float3(1, 0, 0) + (metal.all(P + float3(1.5f, 0, 0), d0, d1, d2, d3, d4, d5) - o) / 1.5f, y = float3(0, 1, 0) + (metal.all(P + float3(0, 1.5f, 0), d0, d1, d2, d3, d4, d5) - o) / 1.5f;
float3 z = float3(0, 0, 1) + (metal.all(P + float3(0, 0, 1.5f), d0, d1, d2, d3, d4, d5) - o) / 1.5f;
return normalize(N.x * cross(y, z) + N.y * cross(z, x) + N.z * cross(x, y));"""
# The paint stays whole and shiny over the folds; it comes off in thin long scratches and a few chips where the metal went in far: bare grey under it.
SCRAPE = BEND + """
float l = length(metal.all(P, d0, d1, d2, d3, d4, d5)); if (l < .3f) return float4(C, Q);
float thin = metal.n(float3(P.x * .035f, P.y * .035f, P.z * 1.5f) + 2.f), where = metal.n(P * .06f + 7.f), chip = metal.n(P * .5f + 31.f);
float off = max(smoothstep(.80f, .85f, thin) * smoothstep(.55f, .7f, where), smoothstep(.88f, .91f, chip) * smoothstep(.6f, .75f, where)) * smoothstep(6.f, 18.f, l);
return float4(lerp(C, float3(.23f, .23f, .24f), off * .65f), lerp(Q, .5f, off));"""
LAMP = BEND + "return C * (1.f - smoothstep(2.f, 6.f, length(metal.all(P, d0, d1, d2, d3, d4, d5))));"
VERSION = hashlib.md5((MOVE + WHEEL + FACE + SCRAPE + LAMP).encode()).hexdigest()[:10]

def soften(m, moving):
    links = []
    def node(cls, **props):
        n = e.create_material_expression(m, cls)
        for a, b in props.items(): n.set_editor_property(a, b)
        return n
    def given(which, otherwise):
        a = e.get_material_property_input_node(m, which)
        return (a, e.get_material_property_input_node_output_name(m, which)) if a else (otherwise(), "")
    grey = lambda *c: lambda: node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(*c, 1))
    here = node(ue.MaterialExpressionLocalPosition, included_offsets=ue.PositionIncludedOffsets.EXCLUDE_OFFSETS)
    dents = [node(ue.MaterialExpressionVectorParameter, parameter_name=f"Dent{k}", use_custom_primitive_data=True, primitive_data_index=FIRST + k * 4, default_value=ue.LinearColor(0, 0, 0, 0)) for k in range(MOST)]
    def code(text, kind, **pins):
        wires = [("P", here, "")] + [(k, *v) if isinstance(v, tuple) else (k, v, "") for k, v in pins.items()] + [(f"A{k}", d, "") for k, d in enumerate(dents)] + [(f"B{k}", d, "A") for k, d in enumerate(dents)]
        names = []
        for letter, *_ in wires: k = ue.CustomInput(); k.set_editor_property("input_name", letter); names.append(k)
        x = node(ue.MaterialExpressionCustom, output_type=kind, inputs=names, code=text, description="Dents")
        for letter, a, out in wires: links.append(e.connect_material_expressions(a, out, x, letter))
        return x
    def turned(a, out, source, target):
        t = node(ue.MaterialExpressionTransform, transform_source_type=getattr(ue.MaterialVectorCoordTransformSource, "TRANSFORMSOURCE_" + source), transform_type=getattr(ue.MaterialVectorCoordTransform, "TRANSFORM_" + target))
        links.append(e.connect_material_expressions(a, out, t, "")); return t
    f3, f4 = ue.CustomMaterialOutputType.CMOT_FLOAT3, ue.CustomMaterialOutputType.CMOT_FLOAT4
    colour, rough = given(P.MP_BASE_COLOR, grey(.5, .5, .5)), given(P.MP_ROUGHNESS, lambda: node(ue.MaterialExpressionConstant, r=.5))
    normal, light, before = given(P.MP_NORMAL, grey(0, 0, 1)), e.get_material_property_input_node(m, P.MP_EMISSIVE_COLOR), e.get_material_property_input_node(m, P.MP_WORLD_POSITION_OFFSET)
    light = light and (light, e.get_material_property_input_node_output_name(m, P.MP_EMISSIVE_COLOR)); before = before and (before, e.get_material_property_input_node_output_name(m, P.MP_WORLD_POSITION_OFFSET))
    number = lambda k: node(ue.MaterialExpressionScalarParameter, parameter_name=f"Moving{k}", use_custom_primitive_data=True, primitive_data_index=k, default_value=0.0)
    bent = turned(code(MOVE % WHEEL, f3, F=number(1), B=number(2), R=number(3), I=number(4)) if moving else code(MOVE % "", f3), "", "LOCAL", "WORLD")
    if before:
        both = node(ue.MaterialExpressionAdd); links += [e.connect_material_expressions(*before, both, "A"), e.connect_material_expressions(bent, "", both, "B")]; bent = both
    links.append(e.connect_material_property(bent, "", P.MP_WORLD_POSITION_OFFSET))
    links.append(e.connect_material_property(turned(code(FACE, f3, N=turned(*normal, "TANGENT", "LOCAL")), "", "LOCAL", "TANGENT"), "", P.MP_NORMAL))
    paint = code(SCRAPE, f4, C=colour, Q=rough)
    rgb = node(ue.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False); last = node(ue.MaterialExpressionComponentMask, r=False, g=False, b=False, a=True)
    links += [e.connect_material_expressions(paint, "", rgb, ""), e.connect_material_expressions(paint, "", last, ""), e.connect_material_property(rgb, "", P.MP_BASE_COLOR), e.connect_material_property(last, "", P.MP_ROUGHNESS)]
    if light: links.append(e.connect_material_property(code(LAMP, f3, C=light), "", P.MP_EMISSIVE_COLOR))
    m.set_editor_property("max_world_position_offset_displacement", 120.0); m.set_editor_property("used_with_nanite", True); m.set_editor_property("used_with_instanced_static_meshes", True)
    assert all(links), f"{m.get_name()}: a wire did not hold ({links.count(False)} of {len(links)})"
    e.recompile_material(m); lib.set_metadata_tag(m, "Dents", VERSION); lib.save_loaded_asset(m)

def copy(path, name):
    if lib.does_asset_exist(f"{HOME}/{name}"): lib.delete_asset(f"{HOME}/{name}")
    return lib.duplicate_asset(path, f"{HOME}/{name}")

made, left = [], []
for start, folder in FROM.items():
    paths = [p.split(".")[0] for p in lib.list_assets(folder, recursive=False)]
    shapes = {p: lib.load_asset(p) for p in paths}
    whole = {p: a for p, a in shapes.items() if isinstance(a, ue.Material) and not any(w in p for w in ("Wheel", "Tire", "Shade"))}
    for p, a in whole.items():
        name = p.split("/")[-1]
        if a.get_editor_property("use_material_attributes") or a.get_editor_property("blend_mode") not in (ue.BlendMode.BLEND_OPAQUE, ue.BlendMode.BLEND_MASKED): left.append(f"{name} ({a.get_editor_property('blend_mode')})")
        soften(copy(p, start + name), name == "Moving"); made.append(start + name)
    # A paint made from another one takes the soft copy of that one as its parent.
    for p, a in shapes.items():
        if isinstance(a, ue.MaterialInstanceConstant) and (up := a.get_editor_property("parent").get_path_name().split(".")[0]) in whole:
            c = copy(p, start + p.split("/")[-1]); e.set_material_instance_parent(c, lib.load_asset(f"{HOME}/{start}{up.split('/')[-1]}")); lib.save_loaded_asset(c); made.append(c.get_name())
with open(os.path.join(ROOT, "target/unreal-dents.txt"), "w") as f: f.write(f"{len(made)} paints can bend: {' '.join(made)}; odd ones: {left}\nDENTS OK\n")
