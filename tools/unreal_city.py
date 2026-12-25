"""Brings the city into Unreal: ground, streets, house walls, and every placed copy, with sun, sky, sea and a start for the car.
Run through tools/unreal-city.zsh. Writes UNREAL CITY OK to target/unreal-city.txt when everything is in its place.
Only files that changed since the last time are loaded again."""
import array, json, os, glob, math, shutil, struct, sys, time, unreal as ue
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
step("surfaces")

# --- Ground, streets and walls.
files = tiles()
marks = {f: mark(f, "tile") for f in files}
new = [f for f in files if not known(f, marks[f], folder_of(f, TILES))]
for f in new:
    remember(f, None)
    for top in (TILES, HITS):
        if lib.does_directory_exist(folder_of(f, top)): lib.delete_directory(folder_of(f, top))
SOLID = ("ground", "roads", "cobbles", "pave", "kerbs", "grass", "houses", "wall", "skin")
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
# Unreal gives no memory back while it runs: all 418 at once took 36 GB, 100 with borrowed fronts and yards 29 GB. So it brings in some, ends, and the script starts it again for the next ones.
SOME = 70
for i in range(0, len(new[:SOME]), 50): bring_in_group(new[:SOME][i:i + 50])
step(f"{len(new[:SOME])} of {len(files)} tiles brought in")
def go_on(word):
    """Ends here; the script starts this file again with a fresh memory."""
    with open(os.path.join(root, "target/unreal-city.txt"), "w") as f: f.write(f"MORE: {word}\n")
    sys.exit(0)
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
    if kind == "far": c.set_editor_property("cast_shadow", False); far += 1; continue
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

# --- The models from art/.
# Unreal turns dots and spaces in names into lines.
def plain_name(s): return "".join(c if c.isalnum() else "_" for c in s)
# The stone of a famous building against its photos, both averaged in linear light, the game from a picture of it: its red, green and blue times this.
# The light and the film of the game make warm stone warmer than the renderer it was built with.
HERO_TINT = {"MaidenTower": (.93, 1, 1.45), "ShirvanshahPalace": (.95, 1, 1.35), "Ismailiyya": (1.06, 1, 1.15), "HeydarMosque": (.97, 1, 1.35), "TazaPirMosque": (.97, 1, 1.35)}
STONES = ("HeroStone", "HeroDressed", "HeroPave", "HeroRock", "HeroCarve", "HeroField", "HeroScript", "HeroStep")
# The great flag of the State Flag Square: the further from its pole (local x, to the left), the wider it swings, in metres. The pole side stands still.
WAVE = """float d = saturate((-P.x / 100.0 - 6.0) / 60.0); float x = -P.x / 100.0;
float a = x * 0.17 - T * 1.9 + P.z / 100.0 * 0.035; float w = 2.6 * sin(a) + 0.9 * sin(a * 2.3 + 1.3) + 0.35 * sin(a * 5.1 + P.z / 100.0 * 0.12);
return float3(0.0, w * sqrt(d) * 100.0, 0.8 * sin(a * 0.5) * d * 100.0);"""
def wave(m, node):
    """Moves the points of a material along with the wind, in the shape's own directions. Gives the wires it laid."""
    pins = []
    for letter in ("P", "T"): k = ue.CustomInput(); k.set_editor_property("input_name", letter); pins.append(k)
    n = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3, inputs=pins, code=WAVE, description="Wave")
    out = node(ue.MaterialExpressionTransform, transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    m.set_editor_property("max_world_position_offset_displacement", 500.0)
    return [e.connect_material_expressions(node(ue.MaterialExpressionLocalPosition), "", n, "P"), e.connect_material_expressions(node(ue.MaterialExpressionTime), "", n, "T"),
            e.connect_material_expressions(n, "", out, ""), e.connect_material_property(out, "", P.MP_WORLD_POSITION_OFFSET)]
# The other cars that drive (BakuTraffic.cpp) wear a second paint for wheels and lamps. Numbers of the car: 0 how far the wheels have turned, 1 and 2 where the front
# and the rear axle are, 3 the radius of the tyre, 4 how far from the middle of the car it begins (cm), 5 how hard it brakes, 0 to 1. The front of a car looks to +y.
TURNS = "float a = P.y > (F + B) * .5 ? F : B; float2 d = float2(P.y - a, P.z - R); if (abs(P.x) < I || dot(d, d) > R * R * 1.03) return 0; float s, c; sincos(W, s, c); return float3(0, d.x * c + d.y * s - d.x, d.y * c - d.x * s - d.y);"
STOPS = "float red = saturate((C.r - 2.2 * max(C.g, C.b) - .04) * 9); return P.y < B - R * .8 && P.z > R * 1.1 ? red * S : 0;"
def number(node,  index): return node(ue.MaterialExpressionScalarParameter, parameter_name=f"Moving{index}", use_custom_primitive_data=True, primitive_data_index=index, default_value=0.0)
def own_code(m, node, code, kind, pins):
    """A few lines of our own in a material. `pins`: letter and where its number comes from. Gives the node and the wires."""
    names = []
    for letter in pins: k = ue.CustomInput(); k.set_editor_property("input_name", letter); names.append(k)
    n = node(ue.MaterialExpressionCustom, output_type=kind, inputs=names, code=code)
    return n, [e.connect_material_expressions(a, "", n, letter) for letter, a in pins.items()]
def changing(name):
    """What a lamp of a traffic light asks its copy: is it my turn? The copy's colour holds `shift` and `green`, see tools/citygen/src/lights.rs. 0 or 1."""
    return (f"float p = frac(T / {city['light_round']:.1f} + D.x); float s = p < D.y ? 2 : p < D.y + {city['light_amber'] / city['light_round']:.5f} ? 1 : 0; "
            f"return s == {('GlowRed', 'GlowAmber', 'GlowGreen').index(name)} ? 1 : 0;")
def models(path):
    """Loads a .glb made to art/BRIEF.md: every part its own shape at zero, with materials made here from what the file says. The ones
    Unreal makes by itself don't work on fine shapes. Gives the shapes by name."""
    tint = HERO_TINT.get(os.path.splitext(os.path.basename(path))[0])
    waves, lights = os.path.basename(path) == "FlagPole.glb", path.endswith("street/Street.glb")
    folder, m5 = folder_of(path, KITS), mark(path, "kit") + (f":{tint}" if tint else "") + (f":body:{TURNS}{STOPS}" if "/cars/" in path else "") + (f":{WAVE}" if waves else "") + (f":{changing('GlowRed')}" if lights else "")
    info = info_of(path)
    if known(path, m5, folder): return {x.get_name(): x for x in shapes_in(folder)}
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
    for k, g in enumerate(paints):
        moving = g.get("moving", False)
        m = ue.AssetToolsHelpers.get_asset_tools().create_asset("Moving" if moving else f"MA_{k}", folder, ue.Material, ue.MaterialFactoryNew())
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
        c = how.get("baseColorFactor", [1, 1, 1, 1])
        rgb = node(ue.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False); links.append(e.connect_material_expressions(node(ue.MaterialExpressionVertexColor), "", rgb, ""))
        colour = times(node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(*c[:3], 1)), "", rgb)
        if "baseColorTexture" in how:
            skin = picture(how["baseColorTexture"], S.SAMPLERTYPE_COLOR, T.TC_DEFAULT)
            colour = times(skin, "RGB", colour)
            if g.get("alphaMode") == "MASK": m.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED); wire(skin, "A", P.MP_OPACITY_MASK)
        if tint and name.startswith(STONES): colour = times(colour, "", node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(*tint, 1)))
        if whole or name.startswith("Tint"): colour = times(colour, "", node(ue.MaterialExpressionPerInstanceCustomData3Vector, const_default_value=ue.LinearColor(0.8, 0.8, 0.8, 1)))
        # The leaves' colours were picked in a renderer where no light came through them: too bright for here, the whole street was lime green.
        if name == "Leaves": colour = times(colour, "", node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(.66, .60, .66, 1)))
        wire(colour, "", P.MP_BASE_COLOR)
        if name == "Leaves":
            # The sun shines through a leaf, a little yellower than it comes back. Without it every crown is black on the side away from the sun.
            m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
            wire(times(colour, "", node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(.34, .36, .15, 1))), "", P.MP_SUBSURFACE_COLOR)
        rough, metal = how.get("roughnessFactor", 1), how.get("metallicFactor", 1)
        if "metallicRoughnessTexture" in how:
            x = picture(how["metallicRoughnessTexture"], S.SAMPLERTYPE_MASKS, T.TC_MASKS)
            wire(times(x, "G", node(ue.MaterialExpressionConstant, r=rough)), "", P.MP_ROUGHNESS)
            wire(times(x, "B", node(ue.MaterialExpressionConstant, r=metal)), "", P.MP_METALLIC)
            if "occlusionTexture" in g: wire(x, "R", P.MP_AMBIENT_OCCLUSION)
        else:
            wire(node(ue.MaterialExpressionConstant, r=rough), "", P.MP_ROUGHNESS); wire(node(ue.MaterialExpressionConstant, r=metal), "", P.MP_METALLIC)
        if "normalTexture" in g: wire(picture(g["normalTexture"], S.SAMPLERTYPE_NORMAL, T.TC_NORMALMAP), "RGB", P.MP_NORMAL)
        # A pane with its own picture shows the sky and the room by day; it only shines at night.
        if (name.startswith("Glow") and "baseColorTexture" not in how) or "emissiveTexture" in g or any(g.get("emissiveFactor", [0])):
            # By day a street lamp is off and a traffic light is bright.
            strong = 0.15 if "Lamp" in name else 14.0 if "Red" in name or "Green" in name or name == "GlowAmber" else 1.0
            shine = g.get("emissiveFactor", c[:3]); shine = shine if any(shine) else c[:3]
            light = node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(*[v * strong for v in shine], 1))
            if "emissiveTexture" in g: light = times(picture(g["emissiveTexture"], S.SAMPLERTYPE_COLOR, T.TC_DEFAULT), "RGB", light)
            if lights and name in ("GlowRed", "GlowAmber", "GlowGreen"):
                pins = []
                for letter in ("T", "D"): k = ue.CustomInput(); k.set_editor_property("input_name", letter); pins.append(k)
                turn = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT1, inputs=pins, code=changing(name), description="Its turn")
                links.extend([e.connect_material_expressions(node(ue.MaterialExpressionTime), "", turn, "T"),
                              e.connect_material_expressions(node(ue.MaterialExpressionPerInstanceCustomData3Vector, const_default_value=ue.LinearColor(0, .5, 0, 1)), "", turn, "D")])
                light = times(light, "", turn)
            wire(light, "", P.MP_EMISSIVE_COLOR)
        if g.get("alphaMode") == "BLEND":
            # Fine shapes can't be see-through. Thin glass is left out: the shop behind it shows.
            m.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED); wire(node(ue.MaterialExpressionConstant, r=0.0), "", P.MP_OPACITY_MASK)
        if waves and name == "Flag": links += wave(m, node)
        if moving:
            here = lambda: node(ue.MaterialExpressionLocalPosition)
            turn, wires = own_code(m, node, TURNS, ue.CustomMaterialOutputType.CMOT_FLOAT3, {"P": here(), "W": number(node, 0), "F": number(node, 1), "B": number(node, 2), "R": number(node, 3), "I": number(node, 4)})
            out = node(ue.MaterialExpressionTransform, transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD)
            links += wires + [e.connect_material_expressions(turn, "", out, ""), e.connect_material_property(out, "", P.MP_WORLD_POSITION_OFFSET)]
            m.set_editor_property("max_world_position_offset_displacement", 120.0)
            lamp, wires = own_code(m, node, STOPS, ue.CustomMaterialOutputType.CMOT_FLOAT1, {"P": here(), "C": colour, "B": number(node, 2), "R": number(node, 3), "S": number(node, 5)})
            links += wires; wire(times(node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(9, .25, .12, 1)), "", lamp), "", P.MP_EMISSIVE_COLOR)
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
        # From far away, leaves and wires grow bigger as they get fewer. Without it, distant trees go bald and wires vanish.
        if path.endswith("Trees.glb") or x.get_name().startswith("Wire"): n.set_editor_property("shape_preservation", ue.NaniteShapePreservation.PRESERVE_AREA)
        x.set_editor_property("nanite_settings", n)
    for x in shapes.values(): harden(x, path); lib.save_loaded_asset(x)
    remember(path, m5)
    return shapes
# What a car can knock into. A post is solid only where the post is, not where its arm reaches. Signs, bins and bushes are too thin to stop it.
POSTS = {"Lamp": 40, "Light": 30, "Pole": 36, "Lyre": 34, "Billboard": 70, "Plane": 58, "Eldar": 40, "Olive": 44, "Cypress": 40, "Mulberry": 58, "Acacia": 38, "Palm": 44, "Metro": 0, "LightBox": 0}
BLOCKS = ("Kiosk", "JunctionBox", "Bollard", "Planter", "Bench", "BinYard", "FlowerPot", "LightBox", "BarrierPost", "Crash", "Median", "YardGarage", "YardTransformer", "YardGazebo", "YardBench", "YardTyre")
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
    name, box = mesh.get_name(), mesh.get_bounding_box()
    size, middle = box.max - box.min, (box.max + box.min) * 0.5
    if "/cars/" in path:
        # The car stands along x or y in Unreal, whichever way the file was turned: the narrow side is its width.
        wide = body(path, name)
        if size.x < size.y: size.x = min(size.x, wide)
        else: size.y = min(size.y, wide)
    if "/cars/" in path or name.startswith(BLOCKS): ue.BakuCrowd.make_solid(mesh, size, middle)
    else:
        wide = next((v for k, v in POSTS.items() if name.startswith(k)), 0)
        if wide: ue.BakuCrowd.make_solid(mesh, ue.Vector(wide, wide, 300), ue.Vector(0, 0, 120))

kit = {}
# Shops and roof things have plain names like Tea and Dish that other kits have too: in the city they are ShopTea and RoofDish.
FIRST = {"shops/Shops": "Shop", "roofs/Roofs": "Roof", "parts/openings/Openings": "Own", "parts/balconies/Balconies": "Own", "parts/stone/Stone": "Own"}
for path in ["astra/Bays", "astra/Promenade", "street/Street", "cars/Cars", "trees/Trees", "seafront/Shore", "oldcity/OldCity", "oldcity/Wall", "shops/Shops", "roofs/Roofs", "parts/openings/Openings", "parts/balconies/Balconies", "parts/stone/Stone"] + ["bigroads/BigRoads"] * any(c["part"].startswith(("LampRoad", "Crash", "Median")) for c in city["copies"]) + ["yards/Yards"] * any(c["part"].startswith(("YardGarage", "GasPipe")) for c in city["copies"]) + ["fronts/" + k for k in ("Yard", "Soviet5", "Stalin", "Soviet9", "Tower", "Glass")]:
    first, path = FIRST.get(path, ""), os.path.join(root, "art", path + ".glb")
    for name, mesh in models(path).items(): kit[first + name] = (mesh, path)
step("models ready")
copies, missing = 0, {}
for c in city["copies"]:
    if c["part"] not in kit: missing[c["part"]] = c["count"]; continue
    mesh, path = kit[c["part"]]
    a = actors.spawn_actor_from_class(ue.BakuCrowd, ue.Vector(0, 0, 0)); a.set_actor_label(c["part"]); a.set_folder_path("City/" + os.path.basename(path)[:-4])
    k = a.get_editor_property("copies"); k.set_static_mesh(mesh)
    if "/cars/" in path or c["part"].startswith(BLOCKS) or any(v and c["part"].startswith(n) for n, v in POSTS.items()): k.set_collision_profile_name("BlockAll")
    # Reflections and soft light see the house behind its windows and balconies, not each of the 400,000 pieces.
    if any(w in path for w in ("/fronts/", "Bays.glb", "OldCity.glb", "/shops/", "/roofs/", "/parts/")): k.set_editor_property("visible_in_ray_tracing", False)
    copies += a.fill(os.path.join(src, "copies.bin"), c["first"], c["count"])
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
    mesh, path = models(k["file"])[k["model"]], k["file"][:-4] + "Hit.glb"
    if not os.path.exists(os.path.join(root, path)): return exact(mesh)
    hit = models(path)[k["model"] + "Hit"]
    if mesh.get_editor_property("complex_collision_mesh") != hit:
        mesh.set_editor_property("complex_collision_mesh", hit); mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        lib.save_loaded_asset(mesh)
    return mesh
for k in city["landmarks"]:
    # The most famous ones are laid stone by stone in a repo of their own (tools/heroes.zsh). Where one is there, it takes the place of our first model.
    hero = f"{root}/art/heroes/{k['model']}.glb"
    if os.path.exists(hero): k["file"] = hero
    mesh = plain_hit(k)
    x, y, z = k["at"]
    a = actors.spawn_actor_from_object(mesh, ue.Vector(x * 100, -y * 100, z * 100), ue.Rotator(0, 0, k["turn"])); a.set_actor_label(k["name"]); a.set_folder_path("City/landmarks")
    # What moves is a shape of its own in the same file, like the flag on its pole.
    for name, more in (models(k["file"]).items() if os.path.exists(hero) else ()):
        if name == k["model"]: continue
        here = ue.Vector(x * 100, -y * 100, z * 100), ue.Rotator(0, 0, k["turn"])
        # "...Turn" goes round and round (BakuTurning.cpp).
        if name.endswith("Turn"): a = actors.spawn_actor_from_class(ue.BakuTurning, *here); a.get_editor_property("shape").set_static_mesh(more)
        else: a = actors.spawn_actor_from_object(more, *here)
        a.set_actor_label(f"{k['name']} {name}"); a.set_folder_path("City/landmarks")
        body = a.get_editor_property("shape") if name.endswith("Turn") else a.static_mesh_component; body.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        # Its shadow keeps still: a new one each picture would cost more than it shows.
        body.set_editor_property("shadow_cache_invalidation_behavior", ue.ShadowCacheInvalidationBehavior.STATIC)
step("landmarks placed")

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
# In a folder of their own: the finished app takes that folder along as it is.
plain = os.path.join(os.environ["BAKU_PROJECT"], "Content/City/Data"); os.makedirs(plain, exist_ok=True)
for file in [os.path.join(src, n) for n in ("city.json", "map.json", "map.png", "traffic.bin")] + [os.path.join(root, "art/letters/FiraSans-Bold.ttf")]:
    shutil.copyfile(file, os.path.join(plain, os.path.basename(file)))
# The game goes to other people: the folders of this Mac have no business in it. The game does not read them.
with open(os.path.join(plain, "city.json"), "r+") as f:
    clean = f.read().replace(root.rstrip("/") + "/", ""); f.seek(0); f.write(clean); f.truncate()
assert os.path.expanduser("~") not in clean, "city.json still names a folder of this Mac"
step("saved")
# Unreal hides print() from its output, so the answer goes to a file.
with open(os.path.join(root, "target/unreal-city.txt"), "w") as f:
    f.write(f"placed {placed} parts from {len(names)} tiles, far land {far}, {copies} of {sum(c['count'] for c in city['copies'])} copies, {len(city['landmarks'])} landmarks\n")
    f.write("time: " + ", ".join(steps) + "\n")
    if missing: f.write("no model for: " + ", ".join(f"{k} {n}" for k, n in sorted(missing.items())) + "\n")
    for x in bad[:4]: f.write(f"WRONG PLACE {x}\n")
    good = names and not bad and not missing and far == 1 and copies == sum(c["count"] for c in city["copies"]) and placed >= len(names) * 2
    f.write("UNREAL CITY OK\n" if good else "UNREAL CITY FAILED\n")
