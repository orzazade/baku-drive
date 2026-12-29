"""Brings the city into Unreal: ground, streets, house walls, and every placed copy, with sun, sky, sea and a start for the car.
Run through tools/unreal-city.zsh. Writes UNREAL CITY OK to target/unreal-city.txt when everything is in its place.
Only files that changed since the last time are loaded again."""
import array, json, os, glob, math, re, shutil, struct, sys, time, unreal as ue
root = os.environ["BAKU_ROOT"]; src = os.path.join(root, "target/city"); only = os.environ.get("BAKU_ONLY", "")
own = os.environ.get("BAKU_TOOLS") or os.path.join(root, "tools"); sys.path.insert(0, own)
from unreal_known import content, loaded, mark, name_of, noted, remember, shrink, tiles
began = time.time(); steps = []
def step(name): steps.append(f"{name} {time.time() - began:.0f} s")
city = json.load(open(os.path.join(src, "city.json")))
# Unreal keeps shapes waiting for each other to save memory. Ours are small, so more of them are built side by side.
for line in ("Editor.AsyncStaticMeshCompilation 1", "Editor.AsyncStaticMeshCompilationMaxConcurrency 12", "Editor.AsyncAssetCompilationMemoryPerCore 1"): ue.SystemLibrary.execute_console_command(None, line)
TILES, HITS, KITS, LEVEL = "/Game/City/Tiles", "/Game/City/Hits", "/Game/City/Kits", "/Game/City/Baku"
lib, e = ue.EditorAssetLibrary, ue.MaterialEditingLibrary
P, S, T = ue.MaterialProperty, ue.MaterialSamplerType, ue.TextureCompressionSettings
# The level comes first: it is quick, and when it fails there is no use in loading tiles.
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem); actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
assert levels.new_level(LEVEL), "could not make the level"

def known(path, m, folder): return noted(path, m) and lib.does_directory_exist(folder)
def folder_of(path, top): return f"{top}/{name_of(path)}"
def info_of(path):
    with open(path, "rb") as f: head = f.read(20); return json.loads(f.read(struct.unpack("<I", head[12:16])[0]))
def shapes_in(folder): return [x for x in map(lib.load_asset, lib.list_assets(folder, recursive=True)) if isinstance(x, ue.StaticMesh)]
def bring_in(paths, top):
    tasks = []
    for path in paths:
        t = ue.AssetImportTask(); t.filename = path; t.destination_path = folder_of(path, top); t.automated = True; t.replace_existing = True; t.save = False; t.async_ = True
        plain = ue.InterchangeGenericAssetsPipeline(); mesh = plain.mesh_pipeline
        # The fine shapes are built once, further down, with our own settings. Places on a long street need exact numbers.
        mesh.set_editor_property("build_nanite", False); mesh.set_editor_property("distance_field_resolution_scale", 0.0); plain.common_meshes_properties.set_editor_property("use_full_precision_u_vs", True)
        mesh.set_editor_property("collision", False)
        # Unreal works out by itself which way every corner looks, unless told not to: then a hill is a heap of flat pieces, and a stone with a fine rim a cushion (found 26 Dec 2026).
        plain.common_meshes_properties.set_editor_property("recompute_normals", False)
        plain.material_pipeline.texture_pipeline.set_editor_property("allow_non_power_of_two", True)
        # The ground and the houses get our own paints. Unreal made one of its own for each shape and threw it away, and with many files at once it fell over that (24 Dec 2026).
        if top == TILES: plain.material_pipeline.set_editor_property("import_materials", False)
        how = ue.InterchangePipelineStackOverride(); how.add_pipeline(plain); t.options = how
        tasks.append(t)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    # The files are read side by side; without `async_` one waits for the other.
    ue.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)

import unreal_looks
look = unreal_looks.make()
# The plain boxes round the pieces of bridges and tunnels: a car runs into them, nobody sees them.
look["unseen"] = look["houses"]
step("surfaces")

# --- Ground, streets and walls.
files = tiles()
marks = {f: mark(f, "tile") for f in files}
new = [f for f in files if not known(f, marks[f], folder_of(f, TILES))]
for f in new:
    remember(f, None)
    for top in (TILES, HITS):
        if lib.does_directory_exist(folder_of(f, top)): lib.delete_directory(folder_of(f, top))
SOLID = ("ground", "roads", "cobbles", "pave", "kerbs", "grass", "houses", "wall", "skin", "unseen")
def name_in(folder, mesh, path):
    """A file with one part gives that part its own name, so look up what it really is."""
    names = [m["name"] for m in info_of(path)["meshes"]]
    return (names[0] if len(names) == 1 else mesh.get_name()).lower()
CACHE = os.path.expanduser("~/Library/Application Support/Epic/UnrealEngine/Common/DerivedDataCache")
def forget_built(since, until):
    """Reading a file makes what wheels touch of every shape once, and our settings make it again. Unreal keeps both in its cache for good; the first ones, written between these times, serve nobody. (Its second cache, Zen, keeps them too and clears itself.)"""
    gone = 0
    for folder, _, names in os.walk(os.path.join(CACHE, "Buckets/LegacyChaosGeometryData")):
        for n in names:
            path = os.path.join(folder, n)
            try:
                about = os.lstat(path)
                if since <= about.st_mtime < until: os.unlink(path); gone += about.st_size
            except FileNotFoundError: pass
    print(f"cache: {gone / 1e9:.2f} GB that nobody needs gone")
def bring_in_group(group):
    start = time.time(); bring_in(group, TILES); read = time.time()
    fresh = [(name_in(folder_of(f, TILES), m, f), m) for f in group for m in shapes_in(folder_of(f, TILES))]
    # This starts one build for every new shape, all side by side. Saving waits for a build, so nothing is saved in this loop.
    # The settings are filled in on a copy: Unreal finishes and starts a build for each setting made on the shape itself, one shape after the other.
    # Wheels touch a shape with every triangle in it, or the car sinks into the road. That one is a copy in a folder of its own: the finished app takes
    # over only what wheels need of it. In the shape itself those triangles would lie in the graphics memory too, 6 GB that nobody ever draws.
    hits = {}
    for f in group:
        for m in shapes_in(folder_of(f, TILES)):
            if name_in(folder_of(f, TILES), m, f).startswith(SOLID): hits[m.get_path_name()] = lib.duplicate_loaded_asset(m, f"{folder_of(f, HITS)}/{m.get_name()}")
    QUIET = ue.PropertyAccessChangeNotifyMode.NEVER
    for hit in hits.values():
        hit.set_editor_property("has_navigation_data", False, QUIET); hit.get_editor_property("body_setup").set_editor_property("collision_trace_flag", ue.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    for name, mesh in fresh:
        # Maps for walking characters: nobody walks here, and they took 2.7 GB of the game's memory.
        # Without a word to the shape: else it is built once more for this, and everything waits for it.
        mesh.set_editor_property("has_navigation_data", False, QUIET)
        if mesh.get_path_name() in hits:
            mesh.set_editor_property("complex_collision_mesh", hits[mesh.get_path_name()], QUIET)
            mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        n = mesh.get_editor_property("nanite_settings").copy(); n.set_editor_property("enabled", True)
        n.set_editor_property("fallback_target", ue.NaniteFallbackTarget.PERCENT_TRIANGLES); n.set_editor_property("fallback_percent_triangles", 0.0)
        mesh.set_editor_property("nanite_settings", n)
    for hit in hits.values(): lib.save_loaded_asset(hit)
    for _, mesh in fresh: lib.save_loaded_asset(mesh)
    forget_built(start, read)
    # A tile is in when every shape of its file lies on the disk. On a full disk a save fails without a word.
    for f in group:
        want, there = len(info_of(f)["meshes"]), len(glob.glob(os.path.join(content, "Tiles", name_of(f), "*.uasset")))
        assert there == want, f"{name_of(f)}: {there} of {want} shapes are on the disk"
        want, there = sum(k.startswith(folder_of(f, TILES) + "/") for k in hits), len(glob.glob(os.path.join(content, "Hits", name_of(f), "*.uasset")))
        assert there == want, f"{name_of(f)}: {there} of {want} shapes for the wheels are on the disk"
        remember(f, marks[f])
        if not only: shrink(f, marks[f])

# --- The models from art/.
# Unreal turns dots and spaces in names into lines.
def plain_name(s): return "".join(c if c.isalnum() else "_" for c in s)
# The stone of a famous building against its photos, both averaged in linear light, the game from a picture of it: its red, green and blue times this.
# The light and the film of the game make warm stone warmer than the renderer it was built with.
HERO_TINT = {"MaidenTower": (.93, 1, 1.45), "ShirvanshahPalace": (.95, 1, 1.35), "Ismailiyya": (1.06, 1, 1.15), "HeydarMosque": (.97, 1, 1.35), "TazaPirMosque": (.97, 1, 1.35)}
STONES = ("HeroStone", "HeroDressed", "HeroPave", "HeroRock", "HeroCarve", "HeroField", "HeroScript", "HeroStep")
# Flags are real cloth, worked out once in Blender and kept as pictures (baku-buildings/flag-pole/WAVE.md, brought here by tools/heroes.zsh). The material reads them back:
# where each dot of the cloth is now, and which way it looks. The great flag of the State Flag Square and the small ones on buildings have sheets of their own.
WAVES = os.path.join(root, "art/heroes/wave")
# The great flag without its pictures would stand stiff, and nobody would say so.
if os.path.exists(os.path.join(root, "art/heroes/FlagPole.glb")):
    for f in ("wave/wave.hlsl", "wave/places.json", "wave/great_offset.exr", "wave/great_normal.png", "wave/small_offset.exr", "wave/small_normal.png", "FlagSmall.glb", "FlagSmallTurkey.glb", "FlagSmallWhite.glb"): assert os.path.exists(os.path.join(root, "art/heroes", f)), f"art/heroes/{f} is missing: tools/heroes.zsh makes it"
def is_flag(path): return os.path.basename(path).startswith("Flag") and not path.endswith("Hit.glb") and os.path.exists(WAVES + "/wave.hlsl")
def cloth_code(small):
    """The two pieces of code of wave.hlsl, for this size of flag."""
    text = re.sub(r"#if FLAG_SMALL\n(.*?)#else\n(.*?)#endif\n", lambda k: k.group(1 if small else 2), open(WAVES + "/wave.hlsl").read(), flags=re.S)
    parts = text.split("// ==== "); assert len(parts) == 4 and parts[1].startswith("OFFSET") and parts[2].startswith("NORMAL"), "wave.hlsl looks different now"
    place, light = (x.split("\n", 1)[1] for x in parts[1:3])
    # K: the small creases of the cloth's own picture, on top of the big folds.
    end = "return float3(n.x, -n.y, n.z);"; assert light.count(end) == 1
    return place, light.replace(end, "return float3(n.x + K.x*.5f, -n.y, n.z + K.y*.5f);")
def flag_mark(path): return ":cloth4:" + "".join(mark(f"{WAVES}/{'small' if 'Small' in path else 'great'}_{w}", "sheet") for w in ("offset.exr", "normal.png")) + "".join(cloth_code("Small" in path))
def sheet(kind, which):
    """One of the pictures: plain numbers, no smaller copies of itself, no squeezing."""
    file, folder = f"{WAVES}/{kind}_{which}", "/Game/City/Flags"; name = f"{kind}_{which.split('.')[0]}"; m = mark(file, "sheet")
    if noted(file, m) and lib.does_asset_exist(f"{folder}/{name}"): return lib.load_asset(f"{folder}/{name}")
    t = ue.AssetImportTask(); t.filename = file; t.destination_path = folder; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = lib.load_asset(f"{folder}/{name}"); assert x, f"{file} did not come in"
    for a, b in (("compression_settings", T.TC_HDR if which.endswith("exr") else T.TC_VECTOR_DISPLACEMENTMAP), ("srgb", False), ("mip_gen_settings", ue.TextureMipGenSettings.TMGS_NO_MIPMAPS), ("address_x", ue.TextureAddress.TA_CLAMP),
                 ("address_y", ue.TextureAddress.TA_CLAMP), ("filter", ue.TextureFilter.TF_BILINEAR), ("never_stream", True), ("virtual_texture_streaming", False), ("power_of_two_mode", ue.TexturePowerOfTwoSetting.NONE)): x.set_editor_property(a, b)
    assert not x.get_editor_property("srgb"); lib.save_loaded_asset(x); remember(file, m); return x
def wave(m, node, small, creases, colour):
    """The cloth in a material: its place, its light, and the sun that shines through it. Gives the wires it laid."""
    kind, F3, F1 = "small" if small else "great", ue.CustomMaterialOutputType.CMOT_FLOAT3, ue.CustomMaterialOutputType.CMOT_FLOAT1
    place, light = cloth_code(small)
    def world(n):
        out = node(ue.MaterialExpressionTransform, transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        links.append(e.connect_material_expressions(n, "", out, "")); return out
    def code(text, out, pins): n, wires = own_code(m, node, text, out, pins); links.extend(wires); return n
    def picture(which): return node(ue.MaterialExpressionTextureObject, texture=sheet(kind, which), sampler_type=S.SAMPLERTYPE_LINEAR_COLOR)
    links, uv = [], node(ue.MaterialExpressionTextureCoordinate, coordinate_index=1)
    # A small flag flutters faster than a large one, and no two of them together.
    size = world(node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(1, 0, 0, 1)))
    time = code("return Now / sqrt(max(length(Size), .01f));", F1, {"Now": node(ue.MaterialExpressionTime), "Size": size})
    phase = code("return frac(dot(floor(At.xy / 50.f), float2(.1371f, .2913f)));", F1, {"At": node(ue.MaterialExpressionObjectPositionWS)})
    links.append(e.connect_material_property(world(code(place, F3, {"UV1": uv, "T": time, "Phase": phase, "Offset": picture("offset.exr")})), "", P.MP_WORLD_POSITION_OFFSET))
    n = world(code(light, F3, {"UV1": uv, "T": time, "Phase": phase, "Normals": picture("normal.png"), "K": creases or node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(0, 0, 1, 1))}))
    links.append(e.connect_material_property(code("return normalize(N) * Side;", F3, {"N": n, "Side": node(ue.MaterialExpressionTwoSidedSign)}), "", P.MP_NORMAL))
    through = code("return C * .45f;", F3, {"C": colour}); links.append(e.connect_material_property(through, "", P.MP_SUBSURFACE_COLOR))
    m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.set_editor_property("tangent_space_normal", False)
    m.set_editor_property("max_world_position_offset_displacement", 400.0 if small else 3200.0)
    return links
# The other cars that drive (BakuTraffic.cpp) wear a second paint for wheels and lamps. Numbers of the car: 0 how far the wheels have turned, 1 and 2 where the front
# and the rear axle are, 3 the radius of the tyre, 4 how far from the middle of the car it begins (cm), 5 how hard it brakes, 0 to 1. The front of a car looks to +y.
# The wheels of a car that drives: they roll by W, and the ones in front are turned by S (radians, to the right).
TURNS = ("bool front = P.y > (F + B) * .5; float a = front ? F : B; float2 d = float2(P.y - a, P.z - R); if (abs(P.x) < I || dot(d, d) > R * R * 1.03) return 0; float s, c; sincos(W, s, c); "
         "float3 q = float3(P.x, d.x * c + d.y * s, d.y * c - d.x * s); if (front) { float m = (P.x > 0 ? 1 : -1) * (I + 10); sincos(S, s, c); float x = q.x - m; q.xy = float2(m + x * c - q.y * s, x * s + q.y * c); } return q - float3(P.x, d.x, d.y);")
# Who sits behind the glass of a car that drives. The cabin and its seats are shapes; from the pane (`G`: how much of the picture of art/cars is glass there, lamps lie lower) the look goes on
# and meets a head, hair, a body and two arms on the wheel. H is the middle of the driver's head, its height 0 for an empty car.
# `N` picks the shirt, and whether somebody sits beside him. Gives the colour, and in the fourth number whether anybody was met.
DRIVER = """
if (HZ < 1) return 0;
bool pane = G < .85 && P.z > HZ - 44;
if (!pane) return 0;
float3 d = -normalize(V); float best = 1e6; float3 col = 0;
const float3 shirts[6] = { float3(.27, .28, .29), float3(.03, .05, .11), float3(.02, .02, .022), float3(.12, .15, .19), float3(.16, .035, .03), float3(.18, .155, .115) };
for (int k = 0; k < 2; k++)
{
    if (k == 1 && frac(N * 7.31) > .38) break;
    float3 o = P - float3(k == 0 ? HX : -HX, HY, HZ); float pick = frac(N * 3.7 + k * .41);
    float3 shirt = shirts[(int)(pick * 5.99)], skin = lerp(float3(.45, .27, .18), float3(.27, .145, .085), frac(pick * 5.3)), hair = lerp(float3(.012, .010, .009), float3(.10, .09, .085), step(.8, frac(pick * 9.1)));
    const float3 at[5] = { float3(0, 0, 0), float3(0, -1.6, 2.2), float3(0, -4, -44), float3(0, -5, -23), float3(0, -3, -12) }, wide[5] = { float3(7.4, 9.2, 11.4), float3(8.3, 9.4, 10.8), float3(18.5, 12, 27.5), float3(23, 9.5, 9), float3(5.6, 6, 8) };
    for (int i = 0; i < 5; i++)
    {
        float3 e = (o - at[i]) / wide[i], f = d / wide[i]; float a = dot(f, f), b = dot(e, f), q = b * b - a * (dot(e, e) - 1);
        if (q <= 0) continue;
        float t = (-b - sqrt(q)) / a; if (t < 0 || t > best) continue;
        float3 h = e + f * t; if (i == 1 && h.z < .3 && h.y > -.3) continue;
        best = t; float3 n = normalize(h / wide[i]); col = (i == 0 || i == 4 ? skin : i == 1 ? hair : shirt) * (.22 + .5 * saturate(n.z * .55 + .35));
    }
    for (int j = 0; j < 2 && k == 0; j++)
    {
        float side = j == 0 ? 1 : -1; float3 A = float3(side * 19, 0, -24), B = float3(side * 14, 40, -31), ba = B - A, oa = o - A;
        float baba = dot(ba, ba), bard = dot(ba, d), baoa = dot(ba, oa), rdoa = dot(d, oa), a = baba - bard * bard, b = baba * rdoa - baoa * bard, q = b * b - a * (baba * dot(oa, oa) - baoa * baoa - 22 * baba);
        if (q <= 0) continue;
        float t = (-b - sqrt(q)) / a, y = baoa + t * bard; if (t < 0 || t > best || y < 0 || y > baba) continue;
        best = t; col = (y > baba * .82 ? skin : shirt) * .4;
    }
    // The seat and its head rest stand behind them: where one of them is nearer, the pane stays clear and shows it.
    const float3 stands[2] = { float3(0, -19, -45), float3(0, -18, -3) }, thick[2] = { float3(25, 6, 33), float3(12.5, 4.5, 8) };
    for (int s = 0; s < 2; s++)
    {
        float3 m = 1 / select(abs(d) < 1e-4, float3(1e-4, 1e-4, 1e-4), d), n = m * (o - stands[s]), w = abs(m) * thick[s], a = -n - w, b = -n + w;
        float near = max(max(a.x, a.y), a.z), far = min(min(b.x, b.y), b.z);
        if (near < far && far > 0 && near < best) { best = max(near, 0); col = -1; }
    }
}
return best < 1e5 && col.x >= 0 ? float4(col, .94) : 0;
"""
# At the back what is red: S is 1 while it brakes, and a little at night (BakuTraffic.cpp). At the front what is pale, left and right of the middle at the height of lamps, once the sun L is under the land.
STOPS = """float red = saturate((C.r - 2.2 * max(C.g, C.b) - .04) * 9), night = saturate((.055 - L.z) * 9.5);
if (P.y < B - R * .8) return P.z > R * 1.1 ? float3(9, .25, .12) * (red * S) : 0;
// Bumpers, grilles and frames of chrome are bright too, but no lamps: they are metal, and less white than the mirror in a lamp (atlas.py in baku-buildings/cars).
bool chrome = (M > .9 && min(C.r, C.b) < .79) || (M > .74 && M < .815);
return P.y > F + R * .3 && abs(P.x) > I * .5 && P.z > R * 1.45 && P.z < R * 3.3 && !chrome ? float3(13, 12, 10) * (night * smoothstep(.2, .45, min(C.r, min(C.g, C.b)))) : 0;"""
def number(node,  index): return node(ue.MaterialExpressionScalarParameter, parameter_name=f"Moving{index}", use_custom_primitive_data=True, primitive_data_index=index, default_value=0.0)
def pin(letter): k = ue.CustomInput(); k.set_editor_property("input_name", letter); return k
def own_code(m, node, code, kind, pins):
    """A few lines of our own in a material. `pins`: letter and where its number comes from. Gives the node and the wires."""
    names = []
    for letter in pins: k = ue.CustomInput(); k.set_editor_property("input_name", letter); names.append(k)
    n = node(ue.MaterialExpressionCustom, output_type=kind, inputs=names, code=code)
    return n, [e.connect_material_expressions(*(a if isinstance(a, tuple) else (a, "")), n, letter) for letter, a in pins.items()]
# Where the wall lies in the pictures of art/fronts: the upper part, without the row of shop signs (art/fronts/atlas.py).
# Rails, ledges and window frames share the white piece on the right: they take a little of it.
# Every number says that it is a short one (f): a choice between .35 and 0 makes long ones, and Metal has none.
WALLS_ONLY = "float w = 0.f; if (U.y < .459f) w = U.x > .334f && U.y > .374f ? 0.f : 1.f; else if (U.x > .8f && U.y < .812f) w = .35f; return lerp(float3(1.f, 1.f, 1.f), D, w);"
ADS = "float k = floor(min(R, .9999f) * 16.f); return U + float2(fmod(k, 2.f) * .5f, floor(k * .5f) * .125f);"
# Water in the air (baku-buildings/fountains/jets.py). U: metres across, and how long this bit of water flies of its whole way. F: seconds of the whole way, and a number of its own.
# The picture runs with the water. Rings of foam (F.x = 0) do not fly, they swell outwards and stir.
STREAM = "float t = F.x > .01f ? (U.y * F.x - T) / .35f + F.y * 7.f : U.y * .5f - T * .6f; return float2(U.x + (F.x > .01f ? 0.f : .12f * sin(T * 1.7f + F.y * 6.3f)), t);"
BLOWN = "float h = saturate(frac(P.z / 1000.f) * 10.f - .6f); return float3(sin(T * 9.f + P.z * .07f) + .6f * sin(T * 17.f + P.z * .11f), cos(T * 7.f + P.z * .06f), 0.f) * 7.f * h;"
# C: how thick the water is. Black dots in place of see-through, as under the cars.
SPRAY = """float d = smoothstep(1 - C, 1.35 - C, S);
float2 p = floor(Parameters.SvPosition.xy) + 5.588238 * (View.StateFrameIndexMod8 % 8);
return d * .9 - frac(52.9829189 * frac(dot(p, float2(.06711056, .00583715)))) + .3333;"""
# The glass of the cars. Fine shapes cannot be see-through: black dots again, fewer the clearer the glass, none where somebody sits behind it (`W`). All the rest of the fittings is whole.
GLASS = """float2 p = floor(Parameters.SvPosition.xy) + 5.588238 * (View.StateFrameIndexMod8 % 8);
return (G > .85 ? 2 : max(G, W)) - frac(52.9829189 * frac(dot(p, float2(.06711056, .00583715)))) + .3333;"""
SHADE = """float2 a = 1 - abs(U.xy * 2 - 1);
float d = .84 * smoothstep(0, .42, a.x) * smoothstep(0, .2, a.y) * smoothstep(.7, .95, N.z);
float2 p = floor(Parameters.SvPosition.xy) + 5.588238 * (View.StateFrameIndexMod8 % 8);
return d - frac(52.9829189 * frac(dot(p, float2(.06711056, .00583715)))) + .3333;"""
def changing(name):
    """What a lamp of a traffic light asks its copy: is it my turn? The copy's colour holds `shift` and `green`, see tools/citygen/src/lights.rs. How much of
    red, green and blue shines. The light for people is green while the cars have red; the plate counts the seconds that are left."""
    phase = (f"float p = frac(T / {city['light_round']:.1f} + D.x); float s = p < D.y ? 2 : p < D.y + {city['light_amber'] / city['light_round']:.5f} ? 1 : 0; ")
    which = {"GlowRed": "s == 0", "LightRed": "s == 0", "GlowAmber": "s == 1", "LightAmber": "s == 1", "GlowGreen": "s == 2", "LightGreen": "s == 2", "LightStop": "s != 0", "LightGo": "s == 0"}
    if name in which: return phase + f"return ({which[name]}) ? 1 : 0;"
    colour = "float3 c = s == 0 ? float3(1, .001, .004) : s == 1 ? float3(1, .36, .012) : float3(.02, 1, .46); "
    # The plate of the light for people has the colour of the people's lamp, not of the cars'.
    if name == "LightCount": colour += "if (D.z > .5) c = s == 0 ? float3(.02, 1, .46) : float3(1, .001, .004); "
    if name == "LightStrip": return phase + colour + "return c;"
    # Two digits of seven bars, drawn from the place on the plate (0 to 1, v down).
    return (phase + colour + f"float left = (s == 0 ? 1 - p : s == 2 ? D.y - p : D.y + {city['light_amber'] / city['light_round']:.5f} - p) * {city['light_round']:.1f}; int n = (int)clamp(ceil(left), 0, 99); "
            "float on = 0; int bits[10] = { 119, 36, 93, 109, 46, 107, 123, 37, 127, 111 }; "
            "for (int k = 0; k < 2; k++) { int d = k == 0 ? n / 10 : n % 10; if (k == 0 && d == 0) continue; int b = bits[d]; "
            "float2 q = float2((U.x - (k == 0 ? .11 : .53)) / .36, (U.y - .14) / .72); if (q.x < 0 || q.x > 1 || q.y < 0 || q.y > 1) continue; "
            "float w = .20, h = .11; bool a = q.y < h, g = abs(q.y - .5) < h * .5, e = q.y > 1 - h, l = q.x < w, r = q.x > 1 - w, up = q.y < .5; "
            "if (((b & 1) && a) || ((b & 2) && l && up) || ((b & 4) && r && up) || ((b & 8) && g) || ((b & 16) && l && !up) || ((b & 32) && r && !up) || ((b & 64) && e)) on = 1; } "
            "return c * on;")
TURNING = ("GlowRed", "GlowAmber", "GlowGreen", "LightRed", "LightAmber", "LightGreen", "LightStop", "LightGo", "LightStrip", "LightCount")
# Pines are thick inside: with a closed core their needles do not get lost far away, and when Unreal makes up for lost ones all the same, a pine 130 m away becomes a black pyramid three times as high.
CLOSED = ("EldarPine",)
def stays_small(shape):
    """Stops the load when the last few triangles of a tree, the ones one sees from far away, reach far beyond the tree itself.
    A pine without a closed core became three times as high. The bare plane tree grows by a third, a little more or less at each load (4.3 m of 12.9 on 28 Dec 2026), and nobody sees that."""
    n = shape.get_editor_property("nanite_settings").copy(); was = n.copy()
    n.set_editor_property("fallback_target", ue.NaniteFallbackTarget.PERCENT_TRIANGLES); n.set_editor_property("fallback_percent_triangles", 0.0004); shape.set_editor_property("nanite_settings", n)
    def size(kind):
        mesh, how = ue.DynamicMesh(), ue.GeometryScriptMeshReadLOD(); how.set_editor_property("lod_type", kind)
        ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(shape, mesh, ue.GeometryScriptCopyMeshFromAssetOptions(), how)
        box = ue.GeometryScript_MeshQueries.get_mesh_bounding_box(mesh); return box.max - box.min
    # Not get_bounding_box: that one grows along with the bad triangles.
    far, own = size(ue.GeometryScriptLODType.RENDER_DATA), size(ue.GeometryScriptLODType.SOURCE_MODEL)
    shape.set_editor_property("nanite_settings", was)
    if max(far.x - own.x, far.y - own.y, far.z - own.z) > 100 + 0.35 * max(own.x, own.y, own.z): raise RuntimeError(f"{shape.get_name()} is {own.x/100:.1f} x {own.y/100:.1f} x {own.z/100:.1f} m, but {far.x/100:.1f} x {far.y/100:.1f} x {far.z/100:.1f} m from far away: see CLOSED")
# The houses of the lanes in the Old City carry no pictures: all wear the paints of one kit, and its stone and plaster take the shade of each copy.
LANE_KIT = os.path.join(root, "art/heroes/LaneKit.glb")
LANE_STONES = ("HeroStone", "HeroRough", "HeroCoat")
def of_lanes(path): return "/heroes/Lane" in path and not path.endswith("Hit.glb") and os.path.normpath(path) != LANE_KIT
def kit_mark(path):
    """What a file of models was made from: the file itself and the paint this script gives it."""
    tint = HERO_TINT.get(os.path.splitext(os.path.basename(path))[0])
    waves, lights = is_flag(path), path.endswith(("street/Street.glb", "spans/StreetLife.glb"))
    return mark(path, "kit") + (f":{tint}" if tint else "") + (f":body:{TURNS}{STOPS}{DRIVER}{SHADE}{GLASS}" if "/cars/" in path else "") + (flag_mark(path) if waves else "") + ("".join(":" + changing(n) for n in TURNING) if lights else "") + (f":{WALLS_ONLY}" if "/fronts/" in path else "") + (f":{CLOSED}" if path.endswith("trees/Trees.glb") else "") + (f":{ADS}" if path.endswith("street/Street.glb") else "") + (":" + kit_mark(LANE_KIT) if of_lanes(path) else "") + (f":{LANE_STONES}" if os.path.normpath(path) == LANE_KIT else "")
def models_known(path): return known(path, kit_mark(path), folder_of(path, KITS))
def models(path):
    """Loads a .glb made to art/BRIEF.md: every part its own shape at zero, with materials made here from what the file says. The ones
    Unreal makes by itself don't work on fine shapes. Gives the shapes by name."""
    tint = HERO_TINT.get(os.path.splitext(os.path.basename(path))[0])
    waves, lights = is_flag(path), path.endswith(("street/Street.glb", "spans/StreetLife.glb"))
    folder, m5 = folder_of(path, KITS), kit_mark(path)
    info = info_of(path)
    if known(path, m5, folder): return {x.get_name(): x for x in shapes_in(folder)}
    if of_lanes(path): models(LANE_KIT)
    # A file of the same name from another place had the same folder: it is gone too, or it would count as loaded when it comes back.
    for other in [p for p in loaded if name_of(p) == name_of(path)]: remember(os.path.join(root, other), None)
    if lib.does_directory_exist(folder): lib.delete_directory(folder)
    bring_in([path], KITS)
    things = [lib.load_asset(a) for a in lib.list_assets(folder, recursive=True)]
    pictures = {x.get_name(): x for x in things if isinstance(x, ue.Texture2D)}
    made = {}
    # Only some paint may change from copy to copy on cars and lamps. House fronts change as a whole: every house has its own shade of stone.
    whole = "/fronts/" in path or os.path.basename(path) in ("Bays.glb", "OldCity.glb")
    paints = info.get("materials", [])
    if path.endswith("cars/Cars.glb"): paints = paints + [dict(g, moving=True) for g in paints if g["name"] == "Fittings"]
    if of_lanes(path): paints, made = [], {plain_name(g["name"]): lib.load_asset(f"{folder_of(LANE_KIT, KITS)}/MA_{k}") for k, g in enumerate(info_of(LANE_KIT)["materials"])}
    for k, g in enumerate(paints):
        moving = g.get("moving", False)
        m = ue.AssetToolsHelpers.get_asset_tools().create_asset("Moving" if moving else "CarShade" if g["name"] == "Shade" else f"MA_{k}", folder, ue.Material, ue.MaterialFactoryNew())
        how, links, name = g.get("pbrMetallicRoughness", {}), [], g["name"]
        def node(cls, **props):
            n = e.create_material_expression(m, cls)
            for a, b in props.items(): n.set_editor_property(a, b)
            return n
        def picture(which, kind, squeeze):
            image = info["images"][info["textures"][which["index"]]["source"]]["name"]
            x = pictures.get(image) or pictures[plain_name(image)]
            x.set_editor_property("power_of_two_mode", ue.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO); x.set_editor_property("virtual_texture_streaming", False)
            # The kind of packing first: Unreal takes a very blue picture for a normal map, and as long as it is one, srgb jumps back to off.
            x.set_editor_property("compression_settings", squeeze); x.set_editor_property("srgb", kind == S.SAMPLERTYPE_COLOR); lib.save_loaded_asset(x)
            assert x.get_editor_property("srgb") == (kind == S.SAMPLERTYPE_COLOR), f"{image} of {path} keeps the wrong kind of colour"
            return node(ue.MaterialExpressionTextureSample, texture=x, sampler_type=kind)
        def times(a, out_a, b, out_b=""):
            n = node(ue.MaterialExpressionMultiply)
            links.extend([e.connect_material_expressions(a, out_a, n, "A"), e.connect_material_expressions(b, out_b, n, "B")]); return n
        def wire(n, out, to): links.append(e.connect_material_property(n, out, to))
        if name == "Shade":
            # The dark patch under a car (tools/car_shade.py). See-through things are drawn by another way than fine shapes, so it is black dots, more of them towards the middle, and the smoothing of the picture melts them together.
            m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT); m.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED)
            m.set_editor_property("used_with_nanite", True); m.set_editor_property("used_with_instanced_static_meshes", True)
            dots, links = own_code(m, node, SHADE, ue.CustomMaterialOutputType.CMOT_FLOAT1, {"U": node(ue.MaterialExpressionTextureCoordinate), "N": node(ue.MaterialExpressionVertexNormalWS)})
            wire(node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(0, 0, 0, 1)), "", P.MP_EMISSIVE_COLOR); wire(dots, "", P.MP_OPACITY_MASK)
            assert all(links), "the shade under the cars: a wire did not connect"
            e.recompile_material(m); lib.save_loaded_asset(m); made[name] = m
            continue
        if name in ("Jet", "Foam"):
            m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided", True)
            m.set_editor_property("used_with_nanite", True); m.set_editor_property("used_with_instanced_static_meshes", True)
            run, links = own_code(m, node, STREAM, ue.CustomMaterialOutputType.CMOT_FLOAT2, {"U": node(ue.MaterialExpressionTextureCoordinate), "F": node(ue.MaterialExpressionTextureCoordinate, coordinate_index=1), "T": node(ue.MaterialExpressionTime)})
            streaks = node(ue.MaterialExpressionTextureSample, texture=unreal_looks.bring("Fountains", "Streaks", "art/spans/Streaks.png", S.SAMPLERTYPE_MASKS), sampler_type=S.SAMPLERTYPE_MASKS)
            links.append(e.connect_material_expressions(run, "", streaks, "UVs"))
            red = node(ue.MaterialExpressionComponentMask, r=True, g=False, b=False, a=False); links.append(e.connect_material_expressions(node(ue.MaterialExpressionVertexColor), "", red, ""))
            hole = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT1, inputs=[pin("C"), pin("S")], code=SPRAY)
            links += [e.connect_material_expressions(red, "", hole, "C"), e.connect_material_expressions(streaks, "R", hole, "S")]
            wire(hole, "", P.MP_OPACITY_MASK); wire(node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(.72, .76, .78, 1)), "", P.MP_BASE_COLOR)
            wire(node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(.45, .48, .50, 1)), "", P.MP_SUBSURFACE_COLOR); wire(node(ue.MaterialExpressionConstant, r=.35), "", P.MP_ROUGHNESS)
            assert all(links), f"{name}: a wire did not connect"
            e.recompile_material(m); lib.save_loaded_asset(m); made[name] = m
            continue
        if name == "Water" and path.endswith(("/Fountains.glb", "/Statues.glb")): made[name] = globals()["look"]["water"]; continue
        if name == "Flame":
            # The eternal fire: it shines by itself, and the sea wind pulls at its tips.
            m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT); m.set_editor_property("used_with_nanite", True); m.set_editor_property("used_with_instanced_static_meshes", True)
            time, here = node(ue.MaterialExpressionTime), node(ue.MaterialExpressionLocalPosition)
            sway, links = own_code(m, node, BLOWN, ue.CustomMaterialOutputType.CMOT_FLOAT3, {"P": here, "T": time})
            rgb = node(ue.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False); links.append(e.connect_material_expressions(node(ue.MaterialExpressionVertexColor), "", rgb, ""))
            shine, more = own_code(m, node, "return C * (7.f + 1.6f * sin(T * 11.f) * sin(T * 7.3f + 1.f));", ue.CustomMaterialOutputType.CMOT_FLOAT3, {"C": rgb, "T": time}); links += more
            wire(shine, "", P.MP_EMISSIVE_COLOR); wire(sway, "", P.MP_WORLD_POSITION_OFFSET); m.set_editor_property("max_world_position_offset_displacement", 40.0)
            assert all(links), "Flame: a wire did not connect"
            e.recompile_material(m); lib.save_loaded_asset(m); made[name] = m
            continue
        c = how.get("baseColorFactor", [1, 1, 1, 1])
        rgb = node(ue.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False); links.append(e.connect_material_expressions(node(ue.MaterialExpressionVertexColor), "", rgb, ""))
        colour = times(node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(*c[:3], 1)), "", rgb)
        # The picture of the counter shows a 27; its live number is drawn by the light alone.
        if name == "LightCount": colour = node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(.012, .012, .014, 1))
        elif "baseColorTexture" in how:
            skin = picture(how["baseColorTexture"], S.SAMPLERTYPE_COLOR, T.TC_DEFAULT)
            if name == "Ads":
                # Sixteen advertisements in one picture, two beside each other: every board shows one of its own, on its back another.
                cell, wires = own_code(m, node, ADS, ue.CustomMaterialOutputType.CMOT_FLOAT2, {"U": node(ue.MaterialExpressionTextureCoordinate), "R": node(ue.MaterialExpressionPerInstanceRandom)})
                links += wires; links.append(e.connect_material_expressions(cell, "", skin, "UVs"))
            colour = times(skin, "RGB", colour)
            if g.get("alphaMode") == "MASK": m.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED); wire(skin, "A", P.MP_OPACITY_MASK)
        if tint and name.startswith(STONES): colour = times(colour, "", node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(*tint, 1)))
        if whole or name.startswith("Tint") or (os.path.normpath(path) == LANE_KIT and name in LANE_STONES):
            own = node(ue.MaterialExpressionPerInstanceCustomData3Vector, const_default_value=ue.LinearColor(0.8, 0.8, 0.8, 1))
            if "/fronts/" in path:
                # The paint of a house goes on its walls, not on its curtains, window frames and shops.
                own, wires = own_code(m, node, WALLS_ONLY, ue.CustomMaterialOutputType.CMOT_FLOAT3, {"U": node(ue.MaterialExpressionTextureCoordinate), "D": own}); links += wires
            colour = times(colour, "", own)
        # The leaves' colours were picked in a renderer where no light came through them: too bright for here, the whole street was lime green.
        if name == "Leaves": colour = times(colour, "", node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(.58, .52, .56, 1)))
        wire(colour, "", P.MP_BASE_COLOR)
        # The paint of a car has a clear layer over it, else it looks like plastic. Unreal's own: a full one, a little rough (from here neither can be set).
        if "KHR_materials_clearcoat" in g.get("extensions", {}): m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_CLEAR_COAT)
        if name == "Leaves":
            # The sun shines through a leaf, a little yellower than it comes back. Without it every crown is black on the side away from the sun.
            m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
            wire(times(colour, "", node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(.34, .36, .15, 1))), "", P.MP_SUBSURFACE_COLOR)
        if name == "Roof" and path.endswith("/FootBridges.glb"):
            # Milky plastic over the footbridges: from inside it shines, it is no dark lid.
            m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
            wire(times(colour, "", node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(.55, .53, .47, 1))), "", P.MP_SUBSURFACE_COLOR)
        rough, metal, masks = how.get("roughnessFactor", 1), how.get("metallicFactor", 1), None
        if "metallicRoughnessTexture" in how:
            x = picture(how["metallicRoughnessTexture"], S.SAMPLERTYPE_MASKS, T.TC_MASKS); masks = (x, "B")
            wire(times(x, "G", node(ue.MaterialExpressionConstant, r=rough)), "", P.MP_ROUGHNESS)
            wire(times(x, "B", node(ue.MaterialExpressionConstant, r=metal)), "", P.MP_METALLIC)
            if "occlusionTexture" in g: wire(x, "R", P.MP_AMBIENT_OCCLUSION)
        else:
            wire(node(ue.MaterialExpressionConstant, r=rough), "", P.MP_ROUGHNESS); wire(node(ue.MaterialExpressionConstant, r=metal), "", P.MP_METALLIC)
        if "normalTexture" in g: wire(picture(g["normalTexture"], S.SAMPLERTYPE_NORMAL, T.TC_NORMALMAP), "RGB", P.MP_NORMAL)
        # A pane with its own picture shows the sky and the room by day; it only shines at night.
        if (name.startswith("Glow") and "baseColorTexture" not in how) or name.startswith("Beacon") or "emissiveTexture" in g or any(g.get("emissiveFactor", [0])):
            # By day a street lamp is off and a traffic light is bright.
            strong = 0.15 if "Lamp" in name else 6.0 if name in TURNING or "Red" in name or "Green" in name else 1.0
            shine = g.get("emissiveFactor", c[:3]); shine = shine if any(shine) else c[:3]
            # A bright red turns orange in the finished picture unless it is as good as pure.
            if name in TURNING and shine[0] > .9 and max(shine[1:3]) < .1: shine, strong = (1., .001, .004), 4.5
            # The lamps of a tunnel are on by day and light it.
            if path.endswith("spans/Tunnels.glb"): strong = 4.0 if name == "GlowSign" else 40.0
            light = node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(*[v * strong for v in shine], 1))
            if name == "GlowSign": light = times(light, "", rgb)
            # White or yellow, as the photos of this tunnel show.
            elif path.endswith("spans/Tunnels.glb"): light = times(light, "", node(ue.MaterialExpressionPerInstanceCustomData3Vector, const_default_value=ue.LinearColor(1, 1, 1, 1)))
            if "emissiveTexture" in g: light = times(picture(g["emissiveTexture"], S.SAMPLERTYPE_COLOR, T.TC_DEFAULT), "RGB", light)
            if name.startswith("Beacon"):
                # The light bar of the road police: two flashes of one colour, then two of the other.
                k = ue.CustomInput(); k.set_editor_property("input_name", "T")
                turn = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3, inputs=[k], description="Its flashes",
                            code=f"float p = frac(T / 1.1 + {0 if name == 'BeaconRed' else .5}); float on = p < .4 && frac(p * 5) < .5 ? 1 : .02; return {'float3(14, .02, .08)' if name == 'BeaconRed' else 'float3(.15, .9, 16)'} * on;")
                links.append(e.connect_material_expressions(node(ue.MaterialExpressionTime), "", turn, "T")); light = turn
            if name == "StreetScreen": light = times(light, "", node(ue.MaterialExpressionConstant, r=6.0))
            if lights and name in TURNING:
                pins, coloured = [], name in ("LightStrip", "LightCount")
                for letter in ("T", "D") + ("U",) * (name == "LightCount"): k = ue.CustomInput(); k.set_editor_property("input_name", letter); pins.append(k)
                turn = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3 if coloured else ue.CustomMaterialOutputType.CMOT_FLOAT1, inputs=pins, code=changing(name), description="Its turn")
                links.extend([e.connect_material_expressions(node(ue.MaterialExpressionTime), "", turn, "T"),
                              e.connect_material_expressions(node(ue.MaterialExpressionPerInstanceCustomData3Vector, const_default_value=ue.LinearColor(0, .5, 0, 1)), "", turn, "D")])
                if name == "LightCount": links.append(e.connect_material_expressions(node(ue.MaterialExpressionTextureCoordinate), "", turn, "U"))
                light = times(node(ue.MaterialExpressionConstant, r=14.0), "", turn) if coloured else times(light, "", turn)
            wire(light, "", P.MP_EMISSIVE_COLOR)
        car_glass = path.endswith("cars/Cars.glb") and g.get("alphaMode") == "BLEND"
        if g.get("alphaMode") == "BLEND" and not car_glass:
            # Fine shapes can't be see-through. Thin glass is left out: the shop behind it shows.
            m.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED); wire(node(ue.MaterialExpressionConstant, r=0.0), "", P.MP_OPACITY_MASK)
        if waves and name.startswith("Flag"): links += wave(m, node, "Small" in name, picture(g["normalTexture"], S.SAMPLERTYPE_NORMAL, T.TC_NORMALMAP) if "normalTexture" in g else None, colour)
        if moving:
            here = lambda: node(ue.MaterialExpressionLocalPosition)
            turn, wires = own_code(m, node, TURNS, ue.CustomMaterialOutputType.CMOT_FLOAT3, {"P": here(), "W": number(node, 0), "F": number(node, 1), "B": number(node, 2), "R": number(node, 3), "I": number(node, 4), "S": number(node, 6)})
            out = node(ue.MaterialExpressionTransform, transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD)
            links += wires + [e.connect_material_expressions(turn, "", out, ""), e.connect_material_property(out, "", P.MP_WORLD_POSITION_OFFSET)]
            m.set_editor_property("max_world_position_offset_displacement", 120.0)
            lamp, wires = own_code(m, node, STOPS, ue.CustomMaterialOutputType.CMOT_FLOAT3, {"P": here(), "C": colour, "F": number(node, 1), "B": number(node, 2), "R": number(node, 3), "S": number(node, 5),
                "I": number(node, 4), "M": masks or node(ue.MaterialExpressionConstant, r=0.0), "L": node(ue.MaterialExpressionSkyAtmosphereLightDirection)})
            links += wires; wire(lamp, "", P.MP_EMISSIVE_COLOR)
            look = node(ue.MaterialExpressionTransform, transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
            links.append(e.connect_material_expressions(node(ue.MaterialExpressionCameraVectorWS), "", look, ""))
            who, wires = own_code(m, node, DRIVER, ue.CustomMaterialOutputType.CMOT_FLOAT4, {"P": here(), "V": look, "G": (skin, "A"), "HX": number(node, 7), "HY": number(node, 8), "HZ": number(node, 9), "N": number(node, 10)})
            links += wires
            part = {k: node(ue.MaterialExpressionComponentMask, r=k == "rgb", g=k == "rgb", b=k == "rgb", a=k == "a") for k in ("rgb", "a")}
            behind = node(ue.MaterialExpressionLinearInterpolate)
            links += [e.connect_material_expressions(who, "", part["rgb"], ""), e.connect_material_expressions(who, "", part["a"], ""), e.connect_material_expressions(colour, "", behind, "A"), e.connect_material_expressions(part["rgb"], "", behind, "B"), e.connect_material_expressions(part["a"], "", behind, "Alpha")]
            wire(behind, "", P.MP_BASE_COLOR)
        if car_glass:
            dots, wires = own_code(m, node, GLASS, ue.CustomMaterialOutputType.CMOT_FLOAT1, {"G": (skin, "A"), "W": part["a"] if moving else node(ue.MaterialExpressionConstant, r=0.0)})
            links += wires; m.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED); wire(dots, "", P.MP_OPACITY_MASK)
        assert all(links), f"material {name}: a wire did not connect"
        m.set_editor_property("two_sided", bool(g.get("doubleSided"))); m.set_editor_property("used_with_nanite", True); m.set_editor_property("used_with_instanced_static_meshes", True)
        e.recompile_material(m); lib.save_loaded_asset(m)
        if not moving: made[plain_name(name)] = m
        if os.path.splitext(os.path.basename(path))[0] in unreal_looks.WORN: unreal_looks.weather(m)
    shapes = {x.get_name(): x for x in things if isinstance(x, ue.StaticMesh)}
    for x in shapes.values():
        slots = list(x.get_editor_property("static_materials"))
        for s in slots: s.set_editor_property("material_interface", made[plain_name(str(s.get_editor_property("material_slot_name")))])
        x.set_editor_property("static_materials", slots)
        n = x.get_editor_property("nanite_settings").copy(); n.set_editor_property("enabled", True)
        # From far away, leaves, wires and the plates of a tower grow bigger as they get fewer. Without it, distant trees go bald, wires vanish and so did the Flame Towers.
        if (path.endswith("Trees.glb") and not x.get_name().startswith(CLOSED)) or x.get_name().startswith("Wire") or ("/heroes/" in path and not path.endswith("Hit.glb")): n.set_editor_property("shape_preservation", ue.NaniteShapePreservation.PRESERVE_AREA)
        x.set_editor_property("nanite_settings", n)
        if path.endswith("Trees.glb"): stays_small(x)
        # The cloth flies that far from the still sheet: without the room it goes out when the sheet leaves the picture.
        if waves and x.get_name().startswith("Flag") and x.get_name() != "FlagPole":
            far = ue.Vector(*[250.0 if "Small" in x.get_name() else 3200.0] * 3)
            x.set_editor_property("positive_bounds_extension", far); x.set_editor_property("negative_bounds_extension", far)
            # Drawn whole at any distance: from 2 km Nanite keeps a few of its points, the wave moves those, and a grey triangle three flags wide hangs in the sky.
            n = x.get_editor_property("nanite_settings").copy(); n.set_editor_property("enabled", False); x.set_editor_property("nanite_settings", n)
    for x in shapes.values(): harden(x, path); lib.save_loaded_asset(x)
    remember(path, m5)
    return shapes
# What a car can knock into. A post is solid only where the post is, not where its arm reaches. Signs, bins and bushes are too thin to stop it.
POSTS = {"Lamp": 40, "Light": 30, "Pole": 36, "Lyre": 34, "Billboard": 70, "Plane": 58, "Eldar": 40, "Olive": 44, "Cypress": 40, "Mulberry": 58, "Acacia": 38, "Palm": 44, "Metro": 0, "LightBox": 0}
BLOCKS = ("RailQuay", "BinQuay", "Kiosk", "JunctionBox", "Bollard", "Planter", "Bench", "BinYard", "FlowerPot", "LightBox", "BarrierPost", "Crash", "Median", "YardGarage", "YardTransformer", "YardGazebo", "YardBench", "YardTyre")
# The small things of the street (art/spans/StreetLife.glb): a stand or a table is a box, a sign its post, and what is flat or high up is nothing to a car.
LIFE_BLOCKS = ("Kiosk", "SnackRack", "BalloonStand", "WaterStack", "PictureRack", "Planter", "Bollard", "HedgeBox", "FruitStand", "FlowerStand", "DrinksFridge", "IceFridge", "StreetSeller", "ShopGoods", "TeaTable", "TeaChair", "MenuBoard", "MelonHeap", "PowerCabinet", "AdColumn", "PosterCase", "PosterLantern", "WaterBarrier", "WorksFence", "KerbRail", "BinPlace", "DominoTable", "TransformerHouse")
LIFE_POSTS = {"Light": 24, "ParkMeter": 24, "ParkSign": 14, "SpeedCamera": 34, "CafeUmbrella": 12}
# The kiosks come from a folder of their own (art/spans/KioskPress.glb and so on) and stand on the street as the other small things do.
KIOSKS = ("spans/KioskPress", "spans/KioskPainters", "spans/KioskHood", "spans/KioskSweets", "spans/KioskThings")
def of_street(path): return "StreetLife" in path or "/spans/Kiosk" in path
def body(path, name):
    """How wide a parked car is below its mirrors, in centimetres. The mirrors stick out 15 cm on each side, and a box round them is a wall of air."""
    with open(path, "rb") as f:
        long = struct.unpack("<I", f.read(20)[12:16])[0]; doc = json.loads(f.read(long)); start = 28 + long
        side = []
        for p in next(m for m in doc["meshes"] if m["name"] == name)["primitives"]:
            a = doc["accessors"][p["attributes"]["POSITION"]]; v = doc["bufferViews"][a["bufferView"]]
            f.seek(start + v.get("byteOffset", 0) + a.get("byteOffset", 0)); at = array.array("f", f.read(12 * a["count"]))
            side += [abs(x) for x, y in zip(at[0::3], at[1::3]) if y < 0.8]
    return 200 * max(side)
def harden(mesh, path):
    mesh.set_editor_property("has_navigation_data", False, ue.PropertyAccessChangeNotifyMode.NEVER)
    # What a car feels of these lies in the "unseen" shape of each tile.
    if "/spans/" in path and not of_street(path) and "/spans/Quay" not in path: return
    name, box = mesh.get_name(), mesh.get_bounding_box()
    size, middle = box.max - box.min, (box.max + box.min) * 0.5
    if "/cars/" in path:
        # The car stands along x or y in Unreal, whichever way the file was turned: the narrow side is its width.
        wide = body(path, name)
        if size.x < size.y: size.x = min(size.x, wide)
        else: size.y = min(size.y, wide)
    life = of_street(path)
    if "/spans/Kiosk" in path and name.startswith("Kiosk") and size.y > 100:
        # The awning reaches out over the pavement at two metres, on the side where less lies before the zero: nobody bumps into it.
        low, high = (box.min.y, min(box.max.y, 10)) if abs(box.min.y) > abs(box.max.y) else (max(box.min.y, -10), box.max.y)
        size.y, middle.y = high - low, (high + low) * 0.5
    if "/cars/" in path or name.startswith(LIFE_BLOCKS if life else BLOCKS): ue.BakuCrowd.make_solid(mesh, size, middle)
    else:
        wide = next((v for k, v in (LIFE_POSTS if life else POSTS).items() if name.startswith(k)), 0)
        if wide: ue.BakuCrowd.make_solid(mesh, ue.Vector(wide, wide, 300), ue.Vector(0, 0, 120))

# Shops and roof things have plain names like Tea and Dish that other kits have too: in the city they are ShopTea and RoofDish.
FIRST = {"shops/Shops": "Shop", "roofs/Roofs": "Roof", "parts/openings/Openings": "Own", "parts/balconies/Balconies": "Own", "parts/stone/Stone": "Own", "spans/Bridges": "Span", "spans/Tunnels": "Tube", "spans/RoadWalls": "Side", "spans/StreetLife": "Life", "spans/FootBridges": "Over", "spans/Statues": "Stat", "spans/Martyrs": "Mart", "spans/Fountains": "Fount", "spans/Underpass": "Under", **{k: "Life" for k in KIOSKS}}
KIT_FILES = ["astra/Bays", "astra/Promenade", "street/Street", "cars/Cars", "trees/Trees", "seafront/Shore", "oldcity/OldCity", "oldcity/Wall", "shops/Shops", "roofs/Roofs", "parts/openings/Openings", "parts/balconies/Balconies", "parts/stone/Stone"] + ["bigroads/BigRoads"] * any(c["part"].startswith(("LampRoad", "Crash", "Median")) for c in city["copies"]) + [k for k in ("spans/Bridges", "spans/Tunnels", "spans/RoadWalls", "spans/StreetLife", "spans/FootBridges", "spans/Statues", "spans/Martyrs", "spans/Fountains", "spans/Underpass") if any(c["part"].startswith(FIRST[k]) for c in city["copies"])] + [k for k in KIOSKS if any(c["part"].startswith("LifeKiosk") for c in city["copies"])] + ["spans/Quay"] * any(c["part"].endswith("Quay") for c in city["copies"]) + ["yards/Yards"] * any(c["part"].startswith(("YardGarage", "GasPipe")) for c in city["copies"]) + ["fronts/" + k for k in ("Yard", "Soviet5", "Stalin", "Soviet9", "Tower", "Glass")] + (["heroes/LaneKit"] + sorted("heroes/" + c["part"] for c in city["copies"] if c["part"].startswith("Lane")))
def go_on(word):
    """Ends here; the script starts this file again with a fresh memory."""
    with open(os.path.join(root, "target/unreal-city.txt"), "w") as f: f.write(f"MORE: {word}\n")
    sys.exit(0)
# The models before the tiles: a mistake in one of them shows after a minute and not after forty.
def of_kit(path): return os.path.join(root, "art", path + ".glb")
for k in city["landmarks"]:
    # The most famous ones are laid stone by stone in a repo of their own (tools/heroes.zsh). Where one is there, it takes the place of our first model.
    k["hero"] = os.path.exists(f"{root}/art/heroes/{k['model']}.glb")
    if k["hero"]: k["file"] = f"{root}/art/heroes/{k['model']}.glb"
def hit_of(path): return path[:-4] + "Hit.glb"
SMALL_FLAGS = {k: f for k, f in ((k, f"{root}/art/heroes/FlagSmall{n}.glb") for k, n in (("azerbaijan", ""), ("turkey", "Turkey"), ("white", "White"))) if is_flag(f) and os.path.exists(f)}
EVERY = list(dict.fromkeys([of_kit(p) for p in KIT_FILES] + [hit_of(of_kit(p)) for p in KIT_FILES if of_lanes(of_kit(p))] + list(SMALL_FLAGS.values()) + [os.path.normpath(os.path.join(root, f)) for k in city["landmarks"] + city["props"] for f in (k["file"], hit_of(k["file"])) if os.path.exists(os.path.join(root, f))]))
waiting = [p for p in EVERY if not models_known(p)]
# Unreal keeps the memory of all it brought in: some files, then a fresh start.
brought = weight = 0
while waiting and brought < 24 and weight < 300e6: weight += os.path.getsize(waiting[0]); models(waiting.pop(0)); brought += 1
if brought: go_on(f"{brought} files of models are in, {len(waiting)} more and {len(new)} tiles to go")
# Unreal gives no memory back while it runs: all 418 at once took 36 GB, 100 with borrowed fronts and yards 29 GB. So it brings in some, ends, and the script starts it again for the next ones.
SOME = 70
for i in range(0, len(new[:SOME]), 50): bring_in_group(new[:SOME][i:i + 50])
step(f"{len(new[:SOME])} of {len(files)} tiles brought in")
if new: go_on(f"{max(len(new) - SOME, 0)} of {len(files)} tiles to go")
names = {os.path.splitext(os.path.basename(f))[0][5:] for f in files if "tile_" in f}
tile, cols, rows, west, south = city["tile"], city["cols"], city["rows"], city["west"], city["south"]
def untouchable(c):
    # Both are needed: without the first, Unreal goes back to what the shape itself says when the level is opened.
    c.set_editor_property("use_default_collision", False); c.set_collision_profile_name("NoCollision")
# The ground and the houses stand in levels of their own, some tiles in each: in one go they took 18 GB for 437 tiles. `unreal-city.zsh` takes the old ones away before a load.
PIECE = 400
pieces = [files[i:i + PIECE] for i in range(0, len(files), PIECE)]
def piece_note(k): return os.path.join(content, f"Ground_{k}.json")
k = next((k for k in range(len(pieces)) if not os.path.exists(piece_note(k))), None)
if k is not None: assert levels.new_level(f"/Game/City/Ground_{k}"), "could not make a level for the ground"
placed, bad, far = 0, [], 0
for name, mesh, f in [(name_in(folder_of(f, TILES), m, f), m, f) for f in (pieces[k] if k is not None else []) for m in shapes_in(folder_of(f, TILES))]:
    kind = name.split("_")[0]
    # The import already moved every tile to its place, so all of them stand at zero.
    a = actors.spawn_actor_from_object(mesh, ue.Vector(0, 0, 0)); a.set_actor_label(name); a.set_folder_path(f"City/{kind}")
    c = a.static_mesh_component; c.set_mobility(ue.ComponentMobility.STATIC); c.set_material(0, look[kind])
    if not kind.startswith(SOLID): untouchable(c)
    if kind == "unseen": c.set_visibility(False); c.set_editor_property("cast_shadow", False); c.set_editor_property("affect_distance_field_lighting", False)
    if kind == "far": c.set_editor_property("cast_shadow", False); far += 1; continue
    # Painted lines lie 3 cm above the road: under a low sun their shadow is a black edge next to each of them.
    if kind == "lines": c.set_editor_property("cast_shadow", False)
    if kind == "ground":
        col, row = (int(v) for v in name.split("_")[1:3])
        x, y = (west + (col + .5) * tile) * 100, -(south + (row + .5) * tile) * 100
        o, half = a.get_actor_bounds(False)
        if abs(o.x - x) + half.x > tile * 50 + 100 or abs(o.y - y) + half.y > tile * 50 + 100 or max(half.x, half.y) < tile * 25 or half.z > 20000: bad.append((name, str(o), str(half)))
    placed += 1
if k is not None:
    assert levels.save_current_level(), "could not save the ground"
    with open(piece_note(k), "w") as f: json.dump([placed, bad, far], f)
    go_on(f"ground {k + 1} of {len(pieces)} stands")
# The main level does not name them: whoever opens it to make the app would open everything at once. The game brings them in itself (BakuGround.cpp).
for k in range(len(pieces)): p, b, n = json.load(open(piece_note(k))); placed += p; bad += b; far += n
step(f"{len(pieces)} pieces of ground stand")
kit = {}
for path in KIT_FILES:
    first, path = FIRST.get(path, ""), of_kit(path)
    for name, mesh in models(path).items(): kit[first + name] = (mesh, path)
step("models ready")
copies, missing, lane_crowds = 0, {}, []
for c in city["copies"]:
    if c["part"] not in kit: missing[c["part"]] = c["count"]; continue
    mesh, path = kit[c["part"]]
    a = actors.spawn_actor_from_class(ue.BakuCrowd, ue.Vector(0, 0, 0)); a.set_actor_label(c["part"]); a.set_folder_path("City/" + os.path.basename(path)[:-4])
    k = a.get_editor_property("copies"); k.set_static_mesh(mesh)
    life = c["part"][4:] if of_street(path) else None
    if "/cars/" in path or (life.startswith(LIFE_BLOCKS + tuple(LIFE_POSTS)) if life else c["part"].startswith(BLOCKS) or any(v and c["part"].startswith(n) for n, v in POSTS.items())): k.set_collision_profile_name("BlockAll")
    # Reflections and soft light see the house behind its windows and balconies, not each of the 400,000 pieces.
    if any(w in path for w in ("/fronts/", "Bays.glb", "OldCity.glb", "/shops/", "/roofs/", "/parts/")): k.set_editor_property("visible_in_ray_tracing", False)
    copies += a.fill(os.path.join(src, "copies.bin"), c["first"], c["count"])
    if of_lanes(path): lane_crowds.append((c["part"], path, k))
step("copies placed")

def exact(mesh):
    """Cars can hit it, and drive through its arches: the exact shape is what they touch."""
    if mesh.get_editor_property("body_setup").get_editor_property("collision_trace_flag") != ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        n = mesh.get_editor_property("nanite_settings").copy(); n.set_editor_property("fallback_target", ue.NaniteFallbackTarget.PERCENT_TRIANGLES); n.set_editor_property("fallback_percent_triangles", 0.3); mesh.set_editor_property("nanite_settings", n)
        lib.save_loaded_asset(mesh)
    return mesh
def plain_hit(k):
    """A model with stones by the million brings a plain shape along for the cars: GovernmentHouseHit.glb beside GovernmentHouse.glb. Its own triangles would take the memory of a whole quarter."""
    mesh, path = models(k["file"])[k["model"]], hit_of(k["file"])
    if not os.path.exists(os.path.join(root, path)): return exact(mesh)
    hit = models(path)[k["model"] + "Hit"]
    if mesh.get_editor_property("complex_collision_mesh") != hit:
        mesh.set_editor_property("complex_collision_mesh", hit); mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        lib.save_loaded_asset(mesh)
    return mesh
for part, path, k in lane_crowds: plain_hit({"file": path, "model": part}); k.set_collision_profile_name("BlockAll")
for k in city["landmarks"]:
    mesh = plain_hit(k)
    x, y, z = k["at"]
    a = actors.spawn_actor_from_object(mesh, ue.Vector(x * 100, -y * 100, z * 100), ue.Rotator(0, 0, k["turn"])); a.set_actor_label(k["name"]); a.set_folder_path("City/landmarks")
    # What moves is a shape of its own in the same file, like the flag on its pole.
    for name, more in (models(k["file"]).items() if k["hero"] else ()):
        if name == k["model"]: continue
        here = ue.Vector(x * 100, -y * 100, z * 100), ue.Rotator(0, 0, k["turn"])
        # "...Turn" goes round and round (BakuTurning.cpp).
        if name.endswith("Turn"): a = actors.spawn_actor_from_class(ue.BakuTurning, *here); a.get_editor_property("shape").set_static_mesh(more)
        else: a = actors.spawn_actor_from_object(more, *here)
        a.set_actor_label(f"{k['name']} {name}"); a.set_folder_path("City/landmarks")
        body = a.get_editor_property("shape") if name.endswith("Turn") else a.static_mesh_component; body.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        # Its shadow keeps still: a new one each picture would cost more than it shows.
        # Cloth lies in its own shadow: that one has to go along.
        if not (name.startswith("Flag") and is_flag(k["file"])): body.set_editor_property("shadow_cache_invalidation_behavior", ue.ShadowCacheInvalidationBehavior.STATIC)
step("landmarks placed")

# The small flags on buildings and squares (baku-buildings/flag-pole/places.json). Their poles are in the buildings.
flying = 0
for f in json.load(open(WAVES + "/places.json"))["flags"] if SMALL_FLAGS else ():
    if f["flag"] not in SMALL_FLAGS: continue
    if f.get("piece"):
        # A piece that stands in many places, like the flags along the Alley of Martyrs.
        spots = []
        for c in city["copies"]:
            if not c["part"].endswith(f["piece"]) or c["part"] not in kit or not kit[c["part"]][1].endswith("/Martyrs.glb"): continue
            with open(os.path.join(src, "copies.bin"), "rb") as b: b.seek(c["first"] * 48); raw = struct.unpack(f"<{c['count'] * 12}f", b.read(c["count"] * 48))
            spots += [(raw[q:q + 3], raw[q + 3]) for q in range(0, len(raw), 12)]
    else: spots = [(k["at"], k["turn"]) for k in city["landmarks"] if k["model"] == f["glb"]]
    cloth = [x for x in models(SMALL_FLAGS[f["flag"]]).values()][0]
    for (x, y, z), turn in spots:
        a_, b_ = math.cos(math.radians(turn)), math.sin(math.radians(turn)); u, v, w = f["top"][0], -f["top"][1], f["top"][2]
        a = actors.spawn_actor_from_object(cloth, ue.Vector((x + u * a_ - v * b_) * 100, (-y + u * b_ + v * a_) * 100, (z + w) * 100), ue.Rotator(0, 0, turn - f["turn"]))
        a.set_actor_scale3d(ue.Vector(f["width"] / 4, f["width"] / 4, f["height"] / 2)); a.set_actor_label(f"Flag {f['glb']}"); a.set_folder_path("City/flags"); flying += 1
        a.static_mesh_component.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
step(f"{flying} small flags fly")

# Single things of the yards we know piece by piece: a gazebo, a slide.
for k in city["props"]:
    x, y, z = k["at"]
    mesh = models(k["file"])[k["model"]]
    # Painted lines lie flat; everything else is solid.
    if mesh.get_bounding_box().max.z > 20: exact(mesh)
    a = actors.spawn_actor_from_object(mesh, ue.Vector(x * 100, -y * 100, z * 100), ue.Rotator(0, 0, k["turn"])); a.set_actor_label(k["name"]); a.set_folder_path("City/yards")
step("yards placed")

# The arms of the automatic barriers are things of their own, because they lift. Their posts are copies.
arm = kit["BarrierArm"][0]
for k in city["barriers"]:
    x, y, z = k["at"]
    a = actors.spawn_actor_from_class(ue.BakuBarrier, ue.Vector(x * 100, -y * 100, z * 100), ue.Rotator(0, 0, k["turn"])); a.set_actor_label("Barrier"); a.set_folder_path("City/barriers")
    c = a.get_editor_property("arm"); c.set_static_mesh(arm); c.set_world_scale3d(ue.Vector(k["arm"] / arm.get_bounding_box().max.x * 100, 1, 1))
step("barriers placed")

def put(cls, at=(0, 0, 0), rot=(0, 0, 0)):
    return actors.spawn_actor_from_class(cls, ue.Vector(*at), ue.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
# How strong, how warm and from where: unreal/Source/BakuDrive/BakuLight.cpp sets that when the game starts. The values here only show in the editor.
sun = put(ue.DirectionalLight, (0, 0, 30000), (0, -33, -47)); s = sun.directional_light_component if hasattr(sun, "directional_light_component") else sun.get_component_by_class(ue.DirectionalLightComponent)
s.set_mobility(ue.ComponentMobility.MOVABLE); s.set_editor_property("intensity", 8.0); s.set_editor_property("atmosphere_sun_light", True); s.set_editor_property("light_source_angle", 0.6)
put(ue.SkyAtmosphere)
# A few white clouds and the haze from the sea.
cloud = put(ue.VolumetricCloud).get_component_by_class(ue.VolumetricCloudComponent); cloud.set_editor_property("layer_bottom_altitude", 2.2); cloud.set_editor_property("layer_height", 3.0)
sky = put(ue.SkyLight, (0, 0, 20000)).get_component_by_class(ue.SkyLightComponent); sky.set_mobility(ue.ComponentMobility.MOVABLE); sky.set_editor_property("real_time_capture", True); sky.set_editor_property("intensity", 2.3)
# Sun that comes back from streets and walls. Without rays Unreal does not work it out, and everything in the shade turns blue.
sky.set_editor_property("lower_hemisphere_is_black", True); sky.set_editor_property("lower_hemisphere_color", ue.LinearColor(0.12, 0.092, 0.064, 1.0))
fog = put(ue.ExponentialHeightFog, (0, 0, city["sea_level"] * 100)).get_component_by_class(ue.ExponentialHeightFogComponent); fog.set_editor_property("fog_density", .010); fog.set_editor_property("fog_height_falloff", .05)
# The haze lies on the land, not on the sky: over the sky it was a dark blue stripe along the horizon. Its own light is that of the bright sky just above the land.
fog.set_editor_property("fog_cutoff_distance", 6000000.0); fog.set_editor_property("fog_inscattering_luminance", ue.LinearColor(.17, .183, .196, 1.0))
plane = actors.spawn_actor_from_object(lib.load_asset("/Engine/BasicShapes/Plane"), ue.Vector(0, 0, city["sea_level"] * 100))
plane.set_actor_scale3d(ue.Vector(60000, 60000, 1)); plane.static_mesh_component.set_material(0, look["sea"]); untouchable(plane.static_mesh_component); plane.set_actor_label("Sea"); plane.tags = ["Sea"]
# 60 km like the far land: the airport lies 18 km from the middle. A plate of 20 km that throws shadows fills the whole shadow map: that was the yellow message on the screen.
plane.static_mesh_component.set_editor_property("cast_shadow", False)
# The end of the map: walls nobody sees, so the car can't drive off the world.
# They follow its outline 3 m inside; `edge` has the map on the left of each piece.
# A city made before the map had an outline of its own is one box.
east, north = west + cols * tile, south + rows * tile
for x0, y0, x1, y1 in city.get("edge") or ((west, south, east, south), (east, south, east, north), (east, north, west, north), (west, north, west, south)):
    long = math.hypot(x1 - x0, y1 - y0); u, v = (x1 - x0) / long, (y1 - y0) / long
    x, y = (x0 + x1) / 2 - v * 3, (y0 + y1) / 2 + u * 3
    w = actors.spawn_actor_from_object(lib.load_asset("/Engine/BasicShapes/Cube"), ue.Vector(x * 100, -y * 100, 5000)); w.set_actor_scale3d(ue.Vector(abs(u) * (long + 6) + abs(v), abs(v) * (long + 6) + abs(u), 400))
    w.set_actor_label("End of the map"); w.set_folder_path("City/edge"); w.set_actor_hidden_in_game(True); w.static_mesh_component.set_editor_property("cast_shadow", False)
# The same light everywhere, or the picture goes pale each time the car looks at something dark.
eye = put(ue.PostProcessVolume); eye.set_editor_property("unbound", True)
q = eye.get_editor_property("settings")
for k, v in {"auto_exposure_min_brightness": 1.0, "auto_exposure_max_brightness": 2.0, "auto_exposure_bias": 1.0, "local_exposure_shadow_contrast_scale": 0.65, "local_exposure_highlight_contrast_scale": 0.85, "indirect_lighting_intensity": 1.5}.items():
    q.set_editor_property("override_" + k, True); q.set_editor_property(k, v)
eye.set_editor_property("settings", q)
a, b = city["start"]["at"], city["start"]["look_at"]
put(ue.PlayerStart, (a[0] * 100, -a[1] * 100, a[2] * 100 + 120), (0, 0, math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))))
assert levels.save_current_level(), "could not save the level"
exec(open(os.path.join(own, "unreal_car.py")).read(), {})
exec(open(os.path.join(own, "unreal_night.py")).read(), {"__file__": os.path.join(own, "unreal_night.py")})
exec(open(os.path.join(own, "unreal_far.py")).read(), {})
exec(open(os.path.join(own, "unreal_dents.py")).read(), {})
# In a folder of their own: the finished app takes that folder along as it is.
plain = os.path.join(os.environ["BAKU_PROJECT"], "Content/City/Data"); os.makedirs(plain, exist_ok=True)
for file in [os.path.join(src, n) for n in ("city.json", "map.json", "map.png", "traffic.bin", "walks.bin", "runs.json")] + [os.path.join(root, "art/letters/FiraSans-Bold.ttf")] + [p for p in [os.path.join(root, "target/people/made/people.json")] if os.path.exists(p)]:   # people.json: a clean start has thrown it away, and without it the city is empty and Rena is not there
    shutil.copyfile(file, os.path.join(plain, os.path.basename(file)))
# The game goes to other people: the folders of this computer have no business in it. The game does not read them.
with open(os.path.join(plain, "city.json"), "r+") as f:
    clean = f.read().replace(root.rstrip("/") + "/", ""); f.seek(0); f.write(clean); f.truncate()
assert os.path.expanduser("~") not in clean, "city.json still names a folder of this computer"
step("saved")
# Unreal hides print() from its output, so the answer goes to a file.
with open(os.path.join(root, "target/unreal-city.txt"), "w") as f:
    f.write(f"placed {placed} parts from {len(names)} tiles, far land {far}, {copies} of {sum(c['count'] for c in city['copies'])} copies, {len(city['landmarks'])} landmarks\n")
    f.write("time: " + ", ".join(steps) + "\n")
    if missing: f.write("no model for: " + ", ".join(f"{k} {n}" for k, n in sorted(missing.items())) + "\n")
    for x in bad[:4]: f.write(f"WRONG PLACE {x}\n")
    good = names and not bad and not missing and far == 1 and copies == sum(c["count"] for c in city["copies"]) and placed >= len(names) * 2
    f.write("UNREAL CITY OK\n" if good else "UNREAL CITY FAILED\n")
