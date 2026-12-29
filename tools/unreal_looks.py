"""The surfaces of the city: every material that is not part of a model from art/. Used by unreal_city.py.
The grounds are photo scans from Poly Haven (art/surfaces, CC0). The code on top adds what a scan can't know: wheel tracks, dust in the
gutter, patches, cracks where a street is old, and the colour the street has in real life (mapdata/streets.json)."""
import hashlib, math, os, unreal as ue
root = os.environ["BAKU_ROOT"]
e, lib = ue.MaterialEditingLibrary, ue.EditorAssetLibrary
P, S, T = ue.MaterialProperty, ue.MaterialSamplerType, ue.TextureCompressionSettings

# How the shader code sees the world. h: a random number per square. n: soft spots. box: 1 inside a rectangle, with an edge as soft as
# one pixel at this distance. crack: how far to the next winding line, in the units of p, so the line is equally thin everywhere. W: place in metres. D: metres from the eye.
TOOLS = """
struct Tools {
  float h(float2 p) { float3 q = frac(float3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
  float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  float box(float2 p, float2 lo, float2 hi, float2 w) { float2 a = saturate((p - lo) / w + .5) * saturate((hi - p) / w + .5); return a.x * a.y; }
  float crack(float2 p) { float a = n(p); float2 g = float2(n(p + float2(.06, 0)) - a, n(p + float2(0, .06)) - a) / .06; return abs(a - .5) / max(length(g), .45); }
} T;
W /= 100; D /= 100;
float px = max(D * .0013, .004);
"""
# Name of the scan: metres it covers, mean colour (measured, linear). The code divides by the mean, so a street gets exactly its own colour.
SCANS = {
    "quay_paving": (3.0, (.4076, .3998, .3748)),
    "asphalt_01": (2.08, (.1014, .0809, .0628)), "asphalt_02": (3.0, (.1156, .1137, .1014)), "asphalt_04": (4.04, (.2429, .2272, .2151)),
    "hexagonal_concrete_paving": (1.6, (.4110, .3357, .2430)), "patterned_cobblestone": (2.5, (.0848, .0741, .0596)), "square_cobblestone": (2.0, (.1556, .1228, .0736)),
    "concrete_pavers_02": (2.0, (.1712, .1195, .0821)), "concrete_pavement": (1.8, (.2171, .1791, .1373)), "concrete_pavement_02": (1.8, (.2448, .2037, .1641)),
    "checkered_pavement_tiles": (2.0, (.1050, .0767, .0528)), "leafy_grass": (2.0, (.3234, .2384, .1082)), "withered_grass": (2.0, (.4306, .3090, .2057)),
    "dirt_floor": (2.07, (.4753, .2652, .1304)), "gravel_floor": (2.25, (.3859, .2598, .1521)),
    "aerial_asphalt_01": (30.0, (.1349, .1234, .1374)), "cracked_concrete": (2.0, (.1910, .1447, .0990)), "white_plaster_02": (2.2, (.2710, .2452, .1976)), "sandstone_blocks_04": (3.0, (.5625, .3785, .2182)),
}
# House and stone colours were read from street photos, and those are warm: asphalt, which is grey, has rgb(136, 129, 122) on them. This takes most of that
# out again. The sun of the game puts its own warmth on top; with both, the whole city was the same yellow cream.
DAYLIGHT = "float3(.98, .975, 1.12)"
def bring(folder, name, path, kind):
    """One picture, brought into Unreal once, and again when its file changed. `kind`: how a material reads it."""
    folder = "/Game/City/Surfaces/" + folder
    with open(f"{root}/{path}", "rb") as f: now = hashlib.md5(f.read()).hexdigest()
    there = lib.load_asset(f"{folder}/{name}") if lib.does_asset_exist(f"{folder}/{name}") else None
    if not there or lib.get_metadata_tag(there, "BakuFile") != now:
        t = ue.AssetImportTask(); t.filename = f"{root}/{path}"; t.destination_path = folder; t.destination_name = name
        t.automated = True; t.replace_existing = True; t.save = False
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        x = lib.load_asset(f"{folder}/{name}"); assert x, f"no picture {path}"
        # The kind of packing first: see `picture` in unreal_city.py.
        x.set_editor_property("compression_settings", {S.SAMPLERTYPE_COLOR: T.TC_DEFAULT, S.SAMPLERTYPE_NORMAL: T.TC_NORMALMAP, S.SAMPLERTYPE_MASKS: T.TC_MASKS}[kind])
        x.set_editor_property("srgb", kind == S.SAMPLERTYPE_COLOR); x.set_editor_property("virtual_texture_streaming", False)
        lib.set_metadata_tag(x, "BakuFile", now); lib.save_loaded_asset(x)
    return lib.load_asset(f"{folder}/{name}")

def fresh(name):
    """An empty material, in place of last time's."""
    if lib.does_asset_exist("/Game/City/" + name): lib.delete_asset("/Game/City/" + name)
    return ue.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/City", ue.Material, ue.MaterialFactoryNew())

def paint(name, code, scans=(), climbs=False, turn=0):
    """A material from a few lines of shader code. The code gets W, D, UV, C (painted colour) and for each scan its colour divided by its
    mean (A, B, E, F), its bumps (AN, BN, ...) and its shade and roughness (AR, BR, ...: x and y). It gives back colour and roughness and may set N, the
    bumps. Roughness below zero means: this spot is a mirror, like metal or tinted glass. A scan is a name, or a name and its size in metres.
    `climbs`: where the ground goes up like a wall, its stones stand on it as on a wall and are not drawn long. `turn`: the rows of stones run this many
    degrees east of north, whatever the way beside them does."""
    m = fresh("M_" + name)
    links = []
    def node(cls, **props):
        n = e.create_material_expression(m, cls)
        for a, b in props.items(): n.set_editor_property(a, b)
        return n
    def join(a, out, b, to): links.append(e.connect_material_expressions(a, out, b, to))
    x = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT4)
    place = node(ue.MaterialExpressionWorldPosition); small = node(ue.MaterialExpressionTruncateLWC); join(place, "", small, "")
    uv = node(ue.MaterialExpressionTextureCoordinate)
    if climbs:
        inputs = []
        for n in "UWS": k = ue.CustomInput(); k.set_editor_property("input_name", n); inputs.append(k)
        lies = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT2, inputs=inputs, code=f"return S.z > .74 ? float2(U.x * {math.cos(math.radians(turn)):.4f} - U.y * {math.sin(math.radians(turn)):.4f}, U.x * {math.sin(math.radians(turn)):.4f} + U.y * {math.cos(math.radians(turn)):.4f}) : float2(abs(S.x) > abs(S.y) ? W.y : W.x, -W.z) / 100;")
        join(uv, "", lies, "U"); join(small, "", lies, "W"); join(node(ue.MaterialExpressionVertexNormalWS), "", lies, "S"); uv = lies
    pins = [("W", small, ""), ("D", node(ue.MaterialExpressionPixelDepth), ""), ("UV", uv, ""), ("C", node(ue.MaterialExpressionVertexColor), "")]
    means = ""
    for letter, one in zip("ABEF", scans):
        which, metres = one if isinstance(one, tuple) else (one, SCANS[one][0])
        at = node(ue.MaterialExpressionMultiply, const_b=1.0 / metres); join(uv, "", at, "A")
        for end, part, kind in (("", "diff", S.SAMPLERTYPE_COLOR), ("N", "nor_dx", S.SAMPLERTYPE_NORMAL), ("R", "arm", S.SAMPLERTYPE_MASKS)):
            t = node(ue.MaterialExpressionTextureSample, texture=bring(which, {"diff": "Colour", "nor_dx": "Bumps", "arm": "Shade"}[part], f"art/surfaces/{which}/{part}.jpg", kind), sampler_type=kind, sampler_source=ue.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
            # A scan of many metres has coarse dots. It is only there for its marks and stains, so it is read softer.
            if metres > 10: t.set_editor_property("mip_value_mode", ue.TextureMipValueMode.TMVM_MIP_BIAS); t.set_editor_property("const_mip_value", 3)
            join(at, "", t, "UVs"); pins.append((letter + end, t, "RGB"))
        means += f"{letter} /= float3{SCANS[which][1]};\n"
    inputs = []
    for n, _, _ in pins:
        k = ue.CustomInput(); k.set_editor_property("input_name", n); inputs.append(k)
    x.set_editor_property("inputs", inputs)
    bumps = ue.CustomOutput(); bumps.set_editor_property("output_name", "N"); bumps.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT3)
    x.set_editor_property("additional_outputs", [bumps])
    x.set_editor_property("code", TOOLS + means + "N = float3(0, 0, 1);\n" + code)
    for n, a, out in pins: join(a, out, x, n)
    k = node(ue.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False)
    join(x, "return", k, ""); links.append(e.connect_material_property(k, "", P.MP_BASE_COLOR))
    for text, to in (("return abs(X.a);", P.MP_ROUGHNESS), ("return X.a < 0 ? 1 : 0;", P.MP_METALLIC)):
        pin = ue.CustomInput(); pin.set_editor_property("input_name", "X")
        k = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT1, inputs=[pin], code=text)
        join(x, "return", k, "X"); links.append(e.connect_material_property(k, "", to))
    if scans: links.append(e.connect_material_property(x, "N", P.MP_NORMAL))
    assert all(links), f"material {name}: a wire did not connect {links}"
    # Without this the game quietly draws plain grey instead.
    m.set_editor_property("used_with_nanite", True); m.set_editor_property("used_with_instanced_static_meshes", True)
    e.recompile_material(m); lib.save_loaded_asset(m)
    return m

def paving(name, scan_name, code="", much=1., turn=0):
    """Stones underfoot in the colour of their street, with spots, old gum and dirt that gathers along walls and kerbs."""
    return paint("Pave" + name.capitalize(), """
float big = T.n(W.xy / 5.3), mid = T.n(W.xy / 1.3 + 9), fine = T.n(W.xy * 3.1);
// The colours were read from photos taken in warm light, and the sun here is warm again: a part of it is taken out.
float3 own = lerp(dot(C.rgb, float3(.3, .6, .1)), C.rgb, .72);
float3 c = own * .74 * lerp(1, A, MUCH) * lerp(1, AR.x, .7) * (.72 + .32 * big + .22 * mid);
// Old gum: round dots of 3 to 5 cm, many in one place and none in the next.
float2 gq = W.xy * 5, gi = floor(gq);
float gum = step(.80, T.h(gi)) * smoothstep(.12, .08, length(frac(gq) - .5 - .6 * float2(T.h(gi + 17) - .5, T.h(gi + 71) - .5)) * (.8 + .5 * T.h(gi + 5))) * step(.55, T.h(floor(W.xy / 2))) * saturate(1.6 - D / 9);
c *= 1 - .28 * gum;
float dirt = smoothstep(.52, .86, T.n(W.xy / 2.1 + 31) * .7 + fine * .3);
c = lerp(c, c * float3(.60, .57, .53), dirt * .75);
float r = saturate(AR.y * .9 + .08 - .1 * gum);
N = AN; N.xy *= .9;
""".replace("MUCH", str(much)) + code + "return float4(c, r);", [scan_name], climbs=True, turn=turn)

WEAR = """struct Tools {
  float h(float2 p) { float3 q = frac(float3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
  float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
} T;
""" + f"A /= float3{SCANS['white_plaster_02'][1]};" + """
float near = saturate(1.4 - D / 3000), dull = smoothstep(.25, .5, R);
float a = T.n(Q / 5.5), b = T.n(float2(Q.x * 1.9, Q.y * .28)), s = T.n(Q * .7 + 9);
// Far away a streak is narrower than a dot of the screen and would flicker: there it is its own average.
b = lerp(b, .5, smoothstep(8000, 30000, D)); s = lerp(s, .5, smoothstep(20000, 60000, D));
// Thin runs inside the wide ones, and a rough edge: with the wide ones alone a plain wall wears army camouflage.
b = lerp(b, .5 + .55 * (b - .5) + .45 * (T.n(float2(Q.x * 7.3 + 5, Q.y * .4)) - .5), 1 - smoothstep(2500, 9000, D));
float dirt = smoothstep(.38, .94, a * .50 + b * .40 + s * .14 + T.n(Q * 3.1) * .12) * lerp(.28, 1, T.n(Q / 19 + 3)) * dull;
OLD = lerp(OLD * lerp(1, """ + DAYLIGHT + """, dull), dot(OLD, .333), .45 * dirt);
return OLD * lerp(1, lerp(dot(A, .333), A, .5), .6 * near * dull) * lerp(1.03, lerp(.68, .80, smoothstep(2500, 9000, D)), dirt) * lerp(1, float3(1.03, .99, .93), s * dull);"""
# Place: metres along the wall and up it; on a ledge or a sill, metres on the ground.
WORDS = {"Wear": WEAR, "Place": "W /= 100; float2 d = float2(-G.y, G.x); return abs(G.z) > .7 ? W.xy : float2(dot(W.xy, d / max(length(d), .01)), W.z);",
    "Size": f"return Q / {SCANS['white_plaster_02'][0]};", "Grain": "OLD.xy += A.xy * .8 * saturate(1.4 - D / 2000) * smoothstep(.25, .5, R); return normalize(OLD);"}
def weather(m):
    """Rain, dust and years on a wall that is only a clean picture: big soft stains, streaks that run down, and close by the grain of real
    plaster. Laid in metres of the world, so no two houses of a kit look the same. Glass and metal (smooth) stay clean."""
    old = e.get_material_property_input_node(m, P.MP_BASE_COLOR)
    if isinstance(old, ue.MaterialExpressionCustom) and old.get_editor_property("description") == "Wear":
        # Worn already, by an earlier run: the wires stay, the words of all four pieces are written again.
        seen, todo = set(), [old, e.get_material_property_input_node(m, P.MP_NORMAL)]
        while todo:
            n = todo.pop()
            if not n or n.get_name() in seen: continue
            seen.add(n.get_name())
            if isinstance(n, ue.MaterialExpressionCustom) and n.get_editor_property("description") in WORDS: n.set_editor_property("code", WORDS[n.get_editor_property("description")])
            todo += e.get_inputs_for_material_expression(m, n)
        assert len(seen) > 4, f"weather on {m.get_name()}: its pieces are not found"
        e.recompile_material(m); lib.save_loaded_asset(m); return m
    out = e.get_material_property_input_node_output_name(m, P.MP_BASE_COLOR)
    rough, rough_out = e.get_material_property_input_node(m, P.MP_ROUGHNESS), e.get_material_property_input_node_output_name(m, P.MP_ROUGHNESS)
    bumps, bumps_out = e.get_material_property_input_node(m, P.MP_NORMAL), e.get_material_property_input_node_output_name(m, P.MP_NORMAL)
    links = []
    def node(cls, **props):
        n = e.create_material_expression(m, cls)
        for a, b in props.items(): n.set_editor_property(a, b)
        return n
    def code(text, size, name, *wires):
        pins = []
        for letter, _, _ in wires: k = ue.CustomInput(); k.set_editor_property("input_name", letter); pins.append(k)
        n = node(ue.MaterialExpressionCustom, output_type=size, inputs=pins, code=text, description=name)
        for letter, a, a_out in wires: links.append(e.connect_material_expressions(a, a_out, n, letter))
        return n
    V = ue.CustomMaterialOutputType
    place = node(ue.MaterialExpressionTruncateLWC); links.append(e.connect_material_expressions(node(ue.MaterialExpressionWorldPosition), "", place, ""))
    facing, far = node(ue.MaterialExpressionVertexNormalWS), node(ue.MaterialExpressionPixelDepth)
    at = code(WORDS["Place"], V.CMOT_FLOAT2, "Place", ("W", place, ""), ("G", facing, ""))
    uv = code(WORDS["Size"], V.CMOT_FLOAT2, "Size", ("Q", at, ""))
    def grain(part, name, kind):
        t = node(ue.MaterialExpressionTextureSample, texture=bring("white_plaster_02", name, f"art/surfaces/white_plaster_02/{part}.jpg", kind), sampler_type=kind, sampler_source=ue.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        links.append(e.connect_material_expressions(uv, "", t, "UVs")); return t
    c = code(WEAR,
        V.CMOT_FLOAT3, "Wear", ("OLD", old, out), ("A", grain("diff", "Colour", S.SAMPLERTYPE_COLOR), "RGB"), ("Q", at, ""), ("D", far, ""), ("R", rough, rough_out))
    links.append(e.connect_material_property(c, "", P.MP_BASE_COLOR))
    if bumps:
        n = code(WORDS["Grain"], V.CMOT_FLOAT3, "Grain", ("OLD", bumps, bumps_out), ("A", grain("nor_dx", "Bumps", S.SAMPLERTYPE_NORMAL), "RGB"), ("D", far, ""), ("R", rough, rough_out))
        links.append(e.connect_material_property(n, "", P.MP_NORMAL))
    assert all(links), f"weather on {m.get_name()}: a wire did not hold {links}"
    e.recompile_material(m); lib.save_loaded_asset(m)
    return m

WORN = ("Yard", "Soviet5", "Stalin", "Soviet9", "Tower", "OldCity", "Bays", "WestTownBays")

def wall(kit):
    """A house wall seen from the yard or from far away: art/fronts/<kit>_Far_*.png, in the shade of its house."""
    m = fresh("M_Wall" + kit)
    links = []
    # On a wall v counts the floors upwards, a picture counts downwards: turned over here, or every window stands on its head (it did until 25 Dec 2026).
    up = e.create_material_expression(m, ue.MaterialExpressionTextureCoordinate); up.set_editor_property("v_tiling", -1.0)
    def picture(which, kind):
        t = e.create_material_expression(m, ue.MaterialExpressionTextureSample); links.append(e.connect_material_expressions(up, "", t, "UVs"))
        t.set_editor_property("texture", bring("Walls/" + kit, which, f"art/{'oldcity' if kit == 'OldCity' else 'fronts'}/{kit}_Far_{which}.png", kind)); t.set_editor_property("sampler_type", kind); return t
    colour, shade = picture("Color", S.SAMPLERTYPE_COLOR), picture("Shade", S.SAMPLERTYPE_MASKS)
    both, tint = e.create_material_expression(m, ue.MaterialExpressionMultiply), e.create_material_expression(m, ue.MaterialExpressionVertexColor)
    k = e.create_material_expression(m, ue.MaterialExpressionComponentMask)
    for q in "rgba": k.set_editor_property(q, q != "a")
    # Green means up in these pictures, and up is where v grows on the wall: the bumps need no turning.
    links += [e.connect_material_expressions(tint, "", k, ""), e.connect_material_expressions(colour, "RGB", both, "A"), e.connect_material_expressions(k, "", both, "B"), e.connect_material_property(both, "", P.MP_BASE_COLOR),
        e.connect_material_property(shade, "R", P.MP_AMBIENT_OCCLUSION), e.connect_material_property(shade, "G", P.MP_ROUGHNESS), e.connect_material_property(shade, "B", P.MP_METALLIC),
        e.connect_material_property(picture("Normal", S.SAMPLERTYPE_NORMAL), "RGB", P.MP_NORMAL)]
    assert all(links), f"wall {kit}: a wire did not connect {links}"
    m.set_editor_property("used_with_nanite", True); e.recompile_material(m); lib.save_loaded_asset(m)
    return m if kit == "Glass" else weather(m)

def panes():
    """Glass walls and shop fronts of houses built from their photo. The colour a photo shows on glass is mostly the sky in it, so the pane itself is dark and only leans
    to that colour; the sky comes from the game. Dark frames every metre and a half, or a long pane looks like a painted wall."""
    m = fresh("M_Skinglass")
    links = []
    def node(cls, **props):
        n = e.create_material_expression(m, cls)
        for a, b in props.items(): n.set_editor_property(a, b)
        return n
    def join(a, out, b, into): links.append(e.connect_material_expressions(a, out, b, into))
    x = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT4)
    pins = [ue.CustomInput() for _ in range(4)]
    for pin, name in zip(pins, ("W", "C", "UV", "D")): pin.set_editor_property("input_name", name)
    x.set_editor_property("inputs", pins)
    x.set_editor_property("code", TOOLS + """
// The picture's measure of glass is three metres (SKINS in own.rs).
// It counts downwards from the street up, so it is turned round.
float2 P = float2(UV.x, -UV.y) * 3, cell = floor(P / float2(1.5, 3)), at = P - cell * float2(1.5, 3);
float upright = min(at.x, 1.5 - at.x), level = min(min(at.y, 3 - at.y), abs(at.y - 2.25));
float bar = max(saturate((.032 - upright) / px + .5) * min(1, .064 / px), saturate((.028 - level) / px + .5) * min(1, .056 / px));
float one = T.h(cell + 17.3), dust = T.n(P * float2(.9, .35)) * .5 + T.n(P * 3.1) * .5;
float3 pane = lerp(dot(C.rgb, .333).xxx, C.rgb, .45) * lerp(.13, .30, one) + .010 + .012 * dust;
return float4(lerp(pane, float3(.050, .052, .056), bar), lerp(.06 + .10 * dust, .45, bar));""")
    join(node(ue.MaterialExpressionWorldPosition), "", x, "W"); join(node(ue.MaterialExpressionVertexColor), "", x, "C")
    join(node(ue.MaterialExpressionTextureCoordinate), "", x, "UV"); join(node(ue.MaterialExpressionPixelDepth), "", x, "D")
    def part(**which): c = node(ue.MaterialExpressionComponentMask, **{**dict(r=False, g=False, b=False, a=False), **which}); join(x, "", c, ""); return c
    links += [e.connect_material_property(part(r=True, g=True, b=True), "", P.MP_BASE_COLOR), e.connect_material_property(part(a=True), "", P.MP_ROUGHNESS)]
    assert all(links), "skin glass: a wire did not hold"
    m.set_editor_property("used_with_nanite", True); e.recompile_material(m); lib.save_loaded_asset(m)
    return m

def skin(kind):
    """The wall of a house built from its photo: a picture of its stone, painted white, times the colour the photo shows. Big soft stains
    and a darker foot keep long walls from looking printed."""
    m = fresh("M_Skin" + kind)
    links = []
    def node(cls, **props):
        n = e.create_material_expression(m, cls)
        for a, b in props.items(): n.set_editor_property(a, b)
        return n
    def join(a, out, b, into): links.append(e.connect_material_expressions(a, out, b, into))
    tint = node(ue.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False); join(node(ue.MaterialExpressionVertexColor), "", tint, "")
    old = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3)
    pins = [ue.CustomInput() for _ in range(5)]
    for pin, name in zip(pins, "WCADG"): pin.set_editor_property("input_name", name)
    old.set_editor_property("inputs", pins)
    old.set_editor_property("code", TOOLS.replace("D /= 100;", "").replace("float px = max(D * .0013, .004);", "") + """
// Q: along the wall and up it. x + y stands still on a wall that runs from north-west to south-east, x - y on the other slant: G, the way the wall looks, tells which one runs.
float2 Q = float2(G.x * G.y > 0 ? W.x - W.y : W.x + W.y, W.z);
float a = T.n(Q / 5.5), b = T.n(float2(Q.x * 1.9, Q.y * .28)), c = T.n(Q * .7 + 9);
// D: centimetres from the eye. Far away a streak is narrower than a dot of the screen and would flicker.
b = lerp(b, .5, smoothstep(8000, 30000, D)); c = lerp(c, .5, smoothstep(20000, 60000, D));
// Soot and rain: soft stains and long streaks, in some places none and in some a lot, greyer than the wall.
// Thin runs inside the wide ones, and a rough edge: with the wide ones alone a plain wall wears army camouflage.
b = lerp(b, .5 + .55 * (b - .5) + .45 * (T.n(float2(Q.x * 7.3 + 5, Q.y * .4)) - .5), 1 - smoothstep(2500, 9000, D));
float dirt = smoothstep(.38, .94, a * .50 + b * .40 + c * .14 + T.n(Q * 3.1) * .12) * lerp(.28, 1, T.n(Q / 19 + 3));
C = lerp(C * """ + DAYLIGHT + """, dot(C, .333), .45 * dirt);
""" + ("""// The picture's peeled spots come back every four metres. They show only where the wall is worn, the rest is plain paint.
A = lerp(float3(.83, .82, .79), A, saturate(T.n(Q / 3.3 + 9) * 2.6 - 1.55));
""" if kind == "plaster" else "") + """return C * A * lerp(1.03, lerp(.68, .80, smoothstep(2500, 9000, D)), dirt) * lerp(float3(1, 1, 1), float3(1.03, .99, .93), c);""")
    join(node(ue.MaterialExpressionWorldPosition), "", old, "W"); join(tint, "", old, "C"); join(node(ue.MaterialExpressionPixelDepth), "", old, "D"); join(node(ue.MaterialExpressionVertexNormalWS), "", old, "G")
    folder = f"art/parts/stone/walls/{kind}"
    if os.path.exists(f"{root}/{folder}/color.jpg"):
        def picture(which, how): return node(ue.MaterialExpressionTextureSample, texture=bring("Skins/" + kind, which, f"{folder}/{which}.jpg", how), sampler_type=how)
        colour, bumps, arm = picture("color", S.SAMPLERTYPE_COLOR), picture("normal", S.SAMPLERTYPE_NORMAL), picture("arm", S.SAMPLERTYPE_MASKS)
        join(colour, "RGB", old, "A")
        links += [e.connect_material_property(bumps, "RGB", P.MP_NORMAL), e.connect_material_property(arm, "R", P.MP_AMBIENT_OCCLUSION), e.connect_material_property(arm, "G", P.MP_ROUGHNESS)]
    else:
        rough, metal = {"metal": (.45, .6), "wood": (.75, .0)}[kind]
        join(node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(1, 1, 1, 1)), "", old, "A")
        links += [e.connect_material_property(node(ue.MaterialExpressionConstant, r=rough), "", P.MP_ROUGHNESS), e.connect_material_property(node(ue.MaterialExpressionConstant, r=metal), "", P.MP_METALLIC)]
    links.append(e.connect_material_property(old, "", P.MP_BASE_COLOR))
    assert all(links), f"skin {kind}: a wire did not hold"
    m.set_editor_property("used_with_nanite", True); e.recompile_material(m); lib.save_loaded_asset(m)
    return m

def make():
    """All surfaces, by the name of the shape they lie on."""
    look = {
    # C.r: how built up the place is. Between houses lies old pale asphalt with dust on it, further out dry earth and yellow grass.
    "ground": paint("Ground", """
float a = T.n(W.xy / 14), b = T.n(W.xy / 2.3), c = T.n(W.xy * 1.7);
// C.b: above a half how deep under a bridge, below a half how green the satellite saw it in August.
float roof = saturate(C.b * 2 - 1), lush = saturate(1 - C.b * 2);
// C: how built up, how near the next way. Yards are paved beside their ways; further off the old asphalt is broken and earth and dry grass come through.
float town = saturate(C.r * 1.3 - .15 + (a - .5) * .5) * saturate(.30 + C.g * .85 + (T.n(W.xy / 7.3 + 31) - .5) * 1.1);
A = lerp(dot(A, .333), A, .7); F = lerp(dot(F, .333), F, .3);
float3 yard = lerp(dot(B, .333), B, .6) * F * float3(.135, .131, .123) * (.78 + .4 * b), earth = A * float3(.176, .154, .120) * (.72 + .5 * a), dry = E * float3(.150, .141, .080);
// Empty ground is no beach: weeds stay green where water stays, over whole fields and in small patches, the rest is straw and dust.
float field = T.n(W.xy / 47 + 19);
dry = lerp(dry, E * float3(.074, .096, .038), max(smoothstep(.44, .68, field * .5 + a * .3 + b * .2) * .85, lush * smoothstep(.12, .5, a * .4 + b * .6)));
// Old asphalt splits along winding lines, dust fills them and weeds grow there.
float split = smoothstep(.022 + px, .008, 3.7 * T.crack(W.xy / 3.7 + .11 * T.n(W.xy * 2.1))) * smoothstep(.48, .66, T.n(W.xy / 8.5 + 77));
float weed = split * smoothstep(.55, .75, T.n(W.xy * 1.3 + 5));
yard = lerp(yard, yard * .38, split * .8); yard = lerp(yard, float3(.060, .082, .030), weed * .8);
float g = smoothstep(.36, .60, T.n(W.xy / 6 + 50) * .55 + c * .25 + field * .2 + lush * .3);
earth = lerp(earth, dry, g);
float k = smoothstep(.3, .7, town + (b - .5) * .5 + (c - .5) * .25);
N = normalize(lerp(lerp(AN, EN, g), BN, k)); N.xy *= .9;
// Under a bridge no rain falls and nothing grows.
earth = lerp(earth, A * float3(.150, .136, .114) * (.62 + .4 * b), roof);
return float4(lerp(earth, yard, k), lerp(.96, BR.y, k));""", ["dirt_floor", "asphalt_04", "withered_grass", "aerial_asphalt_01"]),
    # UV: metres along the street and across it from the middle. C: how worn, how far from a crossing, half the width / 16.
    "roads": paint("Road", """
float worn = C.r, open = C.g, side = C.b * 16 - abs(UV.y);
// An open square: "at a crossing" with the greatest width. No gutter, no lanes, but patches and tar.
float field = step(.995, C.b) * step(C.g, .004);
float big = T.n(W.xy / 11), mid = T.n(W.xy / 2.9 + 17), small = T.n(W.xy * 1.3);
float age = saturate(worn * .85 + (big - .5) * .5 + .08);
// Between fresh and old. In 115 stretches read from photos dry asphalt is a warm grey, rgb(136, 129, 122) on the photo.
// The sun of the game makes it warmer, so the paint is a little bluish. Only a little: more of it and every road in the shade is navy blue.
float3 base = lerp(float3(.037, .040, .047), float3(.106, .112, .131), age);
A = lerp(dot(A, .333), A, .25); B = lerp(dot(B, .333), B, .35); E = lerp(dot(E, .333), E, .3);
// E: thirty metres of a real road from above, with its tyre marks and stains. Close by, single stones show in the tar.
float3 c = base * lerp(1, A, .8) * lerp(1, E, .35) * (.93 + .14 * mid);
c *= 1 + .55 * saturate(1.4 - D / 7) * (T.h(floor(W.xy * 120)) - .5);
float r = saturate(AR.y * .55 + .42);
// Rolled flat by ten thousand wheels: only a fine grain is left.
N = float3(AN.xy * .65, AN.z);
// Cracks where the street is old.
float old = smoothstep(.62, .82, T.n(W.xy / 6.1 + 71) * .75 + worn * .42);
c = lerp(c, base * B * (.8 + .3 * mid), old); N = lerp(N, float3(BN.xy * .6, BN.z), old); r = lerp(r, BR.y, old);
// Long cracks, closed with tar: thin dark winding lines.
float tar = smoothstep(.030 + px, .014, 3.6 * T.crack(UV / float2(5.2, 3.1) + .09 * small + 40)) * smoothstep(.56, .74, T.n(W.xy / 13 + 23) * .7 + worn * .4) * max(open, field);
c = lerp(c, c * .45, tar * .8); r -= .12 * tar;
// Holes that were dug and closed again: squares of newer, darker asphalt with a seam around them.
float2 cell = floor(float2(UV.x / 8.3, UV.y / 3.4)); float who = T.h(cell + 3.7), wide = .25 + .6 * T.h(cell + 9.1), deep = .35 + .55 * T.h(cell + 5.3);
float2 f = frac(float2(UV.x / 8.3, UV.y / 3.4)); float has = step(1 - worn * .30, who) * max(open, field * .8);
float2 w = px / float2(8.3, 3.4) + .004;
float inner = T.box(f, float2(.05, .06), float2(.05 + wide * .9, .06 + deep * .88), w), outer = T.box(f, float2(.045, .045), float2(.055 + wide * .9, .075 + deep * .88), w);
c = lerp(c, c * .30, (outer - inner) * has * .8); c = lerp(c, c * lerp(.55, .8, who * 7 % 1), inner * has); r += .06 * inner * has;
// Wheels polish two tracks in every lane, engines drip between them.
float lane = abs(frac(UV.y / 3.2 + .5) - .5) * 3.2, track = exp(-pow((lane - .78) / .27, 2)), drip = exp(-lane * lane / .10);
c *= 1 - open * (.15 * track + .16 * drip * (.4 + .6 * small)); r -= .04 * track * open;
// Dust and sand lie in the gutter. Where two roads run into each other a spot can lie far beyond the edge of its own road: no gutter there.
float dust = exp(-max(side, 0) / .38) * saturate(1 + (side + .15) * 3) * open * smoothstep(.15, .7, mid * .6 + small * .4 + worn * .3);
c = lerp(c, float3(.205, .172, .128), .62 * dust); r = lerp(r, .95, dust); N.xy *= 1 - .5 * dust;
return float4(c, saturate(r));""", ["asphalt_01", "asphalt_02", "aerial_asphalt_01"]),
    # Blue-grey stone blocks, as in the Old City.
    "cobbles": paint("Cobbles", """
float a = T.n(W.xy / 7), b = T.n(W.xy / 1.7);
float lane = abs(abs(UV.y) - .78), track = exp(-lane * lane / .12);
float3 c = float3(.155, .160, .168) * A * (.78 + .3 * a + .15 * b) * (1 - .12 * track);
N = AN; N.xy *= 1.15;
return float4(c, saturate(AR.y * .8 + .05 - .12 * track));""", ["square_cobblestone"], climbs=True),
    # Paint wears off where wheels roll, and the asphalt shows through.
    "lines": paint("Line", """
// In small crumbs, not in big spots: those looked like camouflage. Far off the crumbs are finer than a dot of the screen and flicker, so they fade.
float far = saturate(D / 22 - .15), crumb = lerp(T.n(W.xy * 31) * .55 + T.n(W.xy * 12) * .45, .5, far);
float gone = smoothstep(.54, .66, crumb * .62 + T.n(W.xy / 2.7) * .38);
float3 c = lerp(C.rgb * (.74 + .3 * T.n(W.xy * 3)) * lerp(1, A, .35), float3(.075, .073, .070) * A, gone * .85);
N = AN; N.xy *= lerp(.35, 1, gone);
return float4(c, lerp(.55, .85, gone));""", ["asphalt_01"]),
    "kerbs": paint("Kerb", """
float2 s = float2(UV.x, UV.y * 1.0); float stone = floor(s.x); float gap = 1 - T.box(float2(frac(s.x), .5), float2(.006, 0), float2(.994, 1), float2(px, 1));
float3 c = C.rgb * """ + DAYLIGHT + """ * lerp(1, A, .8) * (.78 + .3 * T.h(stone.xx) + .15 * T.n(W.xy * 3)) * (1 - .45 * gap * saturate(1.5 - D / 25));
c = lerp(c, float3(.06, .055, .05), smoothstep(.62, .85, T.n(W.xy * 1.1 + 5)) * .6);
N = AN; N.xy *= .6;
return float4(c, .85);""", ["concrete_pavement"]),
    "grass": paint("Grass", """
// C: how green the satellite saw it in August, the driest month: photos of the rest of the year are greener, so only .62 of the dryness counts. Some lawns get water, on others there is straw, dust and a few green tufts. C.b: under a bridge, where nothing grows.
float wild = .62 * (1 - C.r), a = T.n(W.xy / 9), b = T.n(W.xy / 1.9), dry = smoothstep(.50 - .24 * wild, .86 - .22 * wild, a * .62 + b * .38);
float3 c = lerp(A * float3(.060, .080, .030), B * float3(.190, .158, .082), dry * .85) * (.8 + .35 * b);
float bare = max(C.b, .85 * wild * smoothstep(.56, .70, T.n(W.xy / 5.3 + 13) * .6 + T.n(W.xy / 1.1 + 7) * .4));
c = lerp(c, lerp(dot(B, .333), B, .35) * float3(.168, .150, .122) * (.7 + .45 * T.n(W.xy * 1.9)), bare);
N = normalize(lerp(AN, BN, dry));
// C.g: how near bare ground is. There the lawn frays out into the same earth and straw that "ground" has on the other side, so no line runs between them.
float a14 = T.n(W.xy / 14), b2 = T.n(W.xy / 2.3), field = T.n(W.xy / 47 + 19), gone = smoothstep(.42, .72, C.g + (T.n(W.xy / 1.6 + 23) * .6 + T.n(W.xy * 1.9 + 3) * .4 - .5) * .7);
float g = smoothstep(.36, .60, T.n(W.xy / 6 + 50) * .55 + T.n(W.xy * 1.7) * .25 + field * .2);
float3 straw = lerp(B * float3(.150, .141, .080), B * float3(.074, .096, .038), smoothstep(.44, .68, field * .5 + a14 * .3 + b2 * .2) * .85);
c = lerp(c, lerp(lerp(dot(E, .333), E, .7) * float3(.176, .154, .120) * (.72 + .5 * a14), straw, g), gone);
N = normalize(lerp(N, lerp(EN, BN, g), gone));
return float4(c, lerp(.93, .96, gone));""", ["leafy_grass", "withered_grass", "dirt_floor"]),
    "pavegranite": paving("granite", "concrete_pavement_02"), "pavehexagon": paving("hexagon", "hexagonal_concrete_paving"), "pavesetts": paving("setts", "square_cobblestone"),
    "pavebrick": paving("brick", "concrete_pavers_02"), "pavecheck": paving("check", "checkered_pavement_tiles", much=.42), "paveslab": paving("slab", "concrete_pavement"), "pavetar": paving("tar", "asphalt_04"),
    # The Seaside Boulevard: its bands follow the compass and not the shore, measured on three photos. The bumps are turned back with the stones.
    "pavequay": paving("quay", "quay_paving", "N.xy = float2(N.x * .951 + N.y * .309, N.y * .951 - N.x * .309);\n", turn=18),
    # Nizami Street and Fountain Square: dark setts with fish scales of white stone. A spot belongs to the first scale that covers it.
    "pavewaves": paving("waves", "patterned_cobblestone", """
float R = 1.55, edge = 0;
for (int k = 0; k < 4; k++) { float2 q = W.xy / R; float row = floor(q.y * 2) - 1 + k; float2 mid2 = float2((floor(q.x / 2 + .5 * frac(row / 2) * 2 * .5 + .5) - .5 * frac(row / 2) * 2 * .5) * 2, row / 2);
  float d = length(q - mid2); if (d < 1 && q.y >= mid2.y - .001) { edge = T.box(float2(.5, d), float2(0, .915), float2(1, 1.01), px.xx / R); break; } }
c = lerp(c, float3(.52, .50, .45) * lerp(1, A, .4) * (.8 + .25 * mid), edge * .92);
"""),
    # Walls that stand alone: the old city wall, underpasses, bridges. C: the colour of the stone.
    "houses": paint("Stone", """
float a = T.n(W.xy / 5 + W.z / 3), b = T.n(float2(UV.x * 2.3, UV.y * .5) + 11);
float3 c = C.rgb * """ + DAYLIGHT + """ * lerp(1, A, .75) * (.78 + .25 * a + .12 * b);
c *= lerp(.62, 1, smoothstep(.45, .75, b + .15));
N = AN;
return float4(c, .92);""", ["sandstone_blocks_04"]),
    # The colour (1, 0, 1), which no roof has, says: a track of a rail yard lies here (land.rs). It has no shape of its own because the game has room for only so many.
    # Gravel with concrete sleepers every 60 cm and two rusty rails with a bright top. UV there: metres along the track, metres left of its middle.
    "roofs": paint("Roof", """
if (C.r > .9 && C.g < .1 && C.b > .9) {
  float dust = T.n(W.xy / 3.1), fine = T.n(W.xy * 5);
  float3 c = float3(.150, .128, .105) * B * (.7 + .5 * dust);
  N = BN; float rough = .95;
  // Far off the sleepers are finer than a dot of the screen and would flicker: there they are an even, lighter band.
  float fade = saturate(1.6 - px / .12), at = frac(UV.x / .6);
  float sleeper = lerp(.42 * step(abs(UV.y), 1.3), T.box(float2(at, UV.y), float2(.29, -1.3), float2(.71, 1.3), float2(px / .6, px)), fade);
  float3 stone = float3(.30, .285, .26) * (.65 + .3 * T.h(floor(UV.x / .6).xx) + .25 * fine);
  c = lerp(c, lerp(stone, c, .35 * dust), sleeper * .85); N.xy *= 1 - .8 * sleeper;
  float side = abs(abs(UV.y) - .795), rail = saturate((.075 - side) / px + .5), top = saturate((.034 - side) / px + .5);
  c = lerp(c, float3(.085, .046, .028) * (.7 + .5 * fine), rail); c = lerp(c, float3(.42, .41, .40), top); N.xy *= 1 - rail; rough = lerp(rough, .38, top);
  return float4(c, rough);
}
float a = T.n(W.xy / 2.5), b = T.n(W.xy / 9 + 3);
N = AN; N.xy *= .7;
return float4(C.rgb * lerp(1, A, .7) * (.72 + .3 * a + .2 * b), .92);""", ["asphalt_04", "gravel_floor"]),
    # Pools and fountains: small waves, or it looks like green paint.
    "water": paint("Water", """
N = normalize(float3((T.n(W.xy / .8) - .5) * .10, (T.n(W.xy / .8 + 37) - .5) * .10, 1));
// C.b: a pool, its blue-green floor lies close under the water. A lake shows only its dark depth.
return float4(lerp(float3(.016, .040, .044), float3(.050, .200, .195), C.b) * (.75 + .5 * T.n(W.xy / 14)), lerp(.06, .16, C.b));"""),
    "far": paint("Far", """
float a = T.n(W.xy / 300), b = T.n(W.xy / 60);
return float4(lerp(float3(.13, .115, .09), float3(.20, .175, .13), a * .6 + b * .4), .95);"""),
    "sea": paint("Sea", "return float4(float3(.012, .05, .068) * (.9 + .2 * T.n(W.xy / 180)), .10 + .06 * T.n(W.xy / 35));"),
    }
    # Walls no street sees: the picture of the kit whose pieces hang on the front. The oldest kit has no picture of its own.
    for kit in ("Yard", "Soviet5", "Stalin", "Soviet9", "Tower", "Glass", "OldCity"): look["wall" + kit.lower()] = wall(kit)
    for kind in ("stone", "rustic", "plaster", "brick", "tile", "granite", "panel", "glass", "metal", "wood"): look["skin" + kind] = panes() if kind == "glass" else skin(kind)
    look["letters"] = paint("Letters", "return float4(C, .45);")
    look["wallbays"] = look["wallstalin"]
    # The fronts themselves, when they are there already; unreal_city.py does it for one that it brings in anew.
    for kit in WORN:
        for path in lib.list_assets("/Game/City/Kits/" + kit, recursive=False) if lib.does_directory_exist("/Game/City/Kits/" + kit) else []:
            m = lib.load_asset(path)
            if isinstance(m, ue.Material): weather(m)
    return look
