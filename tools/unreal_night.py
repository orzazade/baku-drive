"""Makes what the evening and the night need: /Game/Night/M_Lamps, one step over the finished picture that lights the city from its street lamps, and light in the windows and the lamps
of all materials of the city. tools/unreal_city.py runs it at the end of a load. Alone, on the city that is there:
UnrealEditor-Cmd unreal/BakuDrive.uproject -run=pythonscript -script=tools/unreal_night.py

A real light for each of 40,000 lamps is far too slow, and lights only near the car leave a black city behind them. So the game writes down in a picture where the lamps stand
(BakuNight.cpp): the city is cut into squares of 16 m, and each square has a list of the lamps that reach it. This step looks up the square of a dot, and works out the light of the few lamps in it."""
import json, os, re, struct
import unreal as ue
ROOT = os.environ.get("BAKU_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lib, e, P = ue.EditorAssetLibrary, ue.MaterialEditingLibrary, ue.MaterialProperty

LAMPS = """
float3 Out = S.rgb;
float3 At = W / 100.0;
float Far = length(W - Eye) / 100.0;
if (Far > Reach.x) return Out;   // the sky, and what is too far to see a lamp's light on it
float3 Up = normalize(N.xyz);
float3 Paint = B.rgb * (1.0 - M.r);
// A lamp makes a spot on what is smooth: on a car, a pane and wet stone.
float Rough = max(R.r, 0.14), A2 = Rough * Rough * Rough * Rough;
float3 Shiny = lerp(0.04.xxx, B.rgb, M.r), Look = normalize(Eye - W);
float3 Light = 0, Spot = 0;
int2 Square = int2(floor((At.xy - Grid.xy) / 16.0));
if (all(Square >= 0) && Square.x < int(Grid.z) && Square.y < int(Grid.w))
{
    float2 Corner = Grid.xy + Square * 16.0;
    for (int i = 0; i < 8; i++)
    {
        float4 L = Lamps.Load(int3(Square.x * 8 + i, Square.y, 0));
        if (L.w <= 0) break;
        float Kind = floor(L.w), Strong = (L.w - Kind) * 2.0;
        float3 To = float3(Corner + L.xy, L.z) - At;
        float D2 = dot(To, To), D = sqrt(D2);
        float3 Way = To / D;
        float Edge = saturate(1.0 - pow(D / 28.0, 4));
        // A road lamp shines down, a globe all round. What lies a storey under the street (a passage, a tunnel) gets nothing.
        float Down = Kind < 1.5 ? smoothstep(-0.02, 0.22, Way.z) : smoothstep(-0.9, 0.1, Way.z);
        float Open = smoothstep(15.0, 13.5, To.z);
        // A real globe is as big as a head and never burns the wall next to it: the 14.
        float Falls = Strong * Edge * Edge * Down * Open / (D2 + 14.0);
        float3 Tone = Kind < 1.5 ? Road.rgb : Globe.rgb;
        float Lit = saturate((dot(Up, Way) + 0.12) / 1.12);
        Light += Tone * (Falls * Lit);
        float3 Half = normalize(Way + Look);
        float NH = saturate(dot(Up, Half)), Q = NH * NH * (A2 - 1.0) + 1.0;
        Spot += Tone * (Falls * saturate(dot(Up, Way)) * min(A2 / (3.1416 * Q * Q), 40.0) * (0.25 + 0.75 * pow(1.0 - saturate(dot(Way, Half)), 5)));
    }
}
// The headlights of the cars near the eye: they stand in the last row of the list.
float3 Beam = 0;
for (int c = 0; Far < 210.0 && c < int(Cars.w); c++)
{
    float3 To = Cars.xyz + Lamps.Load(int3(c * 2, Grid.w, 0)).xyz - At, Along = Lamps.Load(int3(c * 2 + 1, Grid.w, 0)).xyz;
    float D2 = dot(To, To);
    if (D2 > 2500.0) continue;
    float3 Way = To / sqrt(D2);
    float Cone = smoothstep(0.80, 0.985, -dot(Way, Along)), Edge = saturate(1.0 - D2 / 2500.0);
    Beam += Cone * Edge * Edge * saturate(dot(Up, Way) + 0.02) / (D2 + 6.0);
}
Light += Head.rgb * (Beam * Head.a);
// The glow of the city from its own sky and streets: no corner of a real city is black.
float3 Air = Glow.rgb * (0.6 + 0.4 * Up.z);
float Haze = exp(-Far / Reach.y);
// What is smooth mirrors the town: a warm band of lamps and windows round the horizon, nothing above it and nothing below. Without it a car at night is made of clay.
float3 Goes = reflect(-Look, Up);
float Turn = atan2(Goes.y, Goes.x) * 9.0, Patch = 0.35 + 0.65 * pow(0.5 + 0.5 * sin(Turn + 1.7 * sin(Turn * 0.37 + 2.0) + At.x * 0.03 + At.y * 0.021), 2);
float Band = exp(-(Goes.z - 0.10) * (Goes.z - 0.10) * 69.4) + 0.25 * exp(-(Goes.z - 0.42) * (Goes.z - 0.42) * 100.0);
float Near = saturate(dot(Light, 0.3333.xxx) * Power.x * 3.0 + 0.15);
// The coat over the paint mirrors in the colour of the lamps, not in its own: red paint turned orange.
float3 Coat = Globe.rgb * (Band * Patch * Near * saturate(1.0 - Rough * 2.4) * (0.04 + 0.5 * pow(1.0 - saturate(dot(Look, Up)), 4)) * Power.z);
return Out + (Paint * (Light * Power.x + Air * O.r) + Shiny * 6.0 * Spot * Power.x * Power.y + Coat * step(0.001, Power.x)) * Haze;
"""

def make():
    folder, name = "/Game/Night", "M_Lamps"
    if lib.does_asset_exist(f"{folder}/{name}"): lib.delete_asset(f"{folder}/{name}")
    m = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, ue.Material, ue.MaterialFactoryNew())
    m.set_editor_property("material_domain", ue.MaterialDomain.MD_POST_PROCESS)
    m.set_editor_property("blendable_location", ue.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF)
    links = []
    def node(cls, **props):
        n = e.create_material_expression(m, cls)
        for a, b in props.items(): n.set_editor_property(a, b)
        return n
    def small(cls):
        t = node(ue.MaterialExpressionTruncateLWC); links.append(e.connect_material_expressions(node(cls), "", t, "")); return t
    def seen(which): return node(ue.MaterialExpressionSceneTexture, scene_texture_id=getattr(ue.SceneTextureId, which))
    def four(name, *v): return node(ue.MaterialExpressionVectorParameter, parameter_name=name, default_value=ue.LinearColor(*v))
    # The list of lamps comes from the game. Until then: any picture without a colour space.
    blank = None
    for path in ("/Engine/EngineMaterials/BaseFlattenLinearColor", "/Engine/EngineResources/Black", "/Engine/EngineMaterials/DefaultBloomKernel"):
        t = lib.load_asset(path) if lib.does_asset_exist(path) else None
        if t and not t.get_editor_property("srgb"): blank = t; break
    assert blank, "no plain picture to start from"
    pins = [("S", seen("PPI_POST_PROCESS_INPUT0"), "Color"), ("B", seen("PPI_BASE_COLOR"), "Color"), ("N", seen("PPI_WORLD_NORMAL"), "Color"), ("R", seen("PPI_ROUGHNESS"), "Color"),
        ("M", seen("PPI_METALLIC"), "Color"), ("O", seen("PPI_AMBIENT_OCCLUSION"), "Color"), ("W", small(ue.MaterialExpressionWorldPosition), ""), ("Eye", small(ue.MaterialExpressionCameraPositionWS), ""),
        ("Lamps", node(ue.MaterialExpressionTextureObjectParameter, parameter_name="Lamps", texture=blank, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR), ""),
        ("Grid", four("Grid", 0, 0, 0, 0), "RGBA"), ("Road", four("Road", 1, .84, .62, 1), "RGBA"), ("Globe", four("Globe", 1, .66, .34, 1), "RGBA"), ("Glow", four("Glow", .0012, .0011, .0011, 1), "RGBA"),
        ("Power", four("Power", 1, 1, .2, 0), "RGBA"), ("Cars", four("Cars", 0, 0, 0, 0), "RGBA"), ("Head", four("Head", 1, .94, .84, 5), "RGBA"), ("Reach", four("Reach", 9000, 5000, 0, 0), "RGBA")]
    inputs = []
    for letter, _, _ in pins: k = ue.CustomInput(); k.set_editor_property("input_name", letter); inputs.append(k)
    x = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3, inputs=inputs, code=LAMPS, description="Lamps")
    for letter, a, out in pins:
        ok = e.connect_material_expressions(a, out, x, letter); links.append(ok)
        if not ok: ue.log_error(f"NIGHT: {letter} is not wired")
    links.append(e.connect_material_property(x, "", P.MP_EMISSIVE_COLOR))
    assert all(links), f"lamps: a wire did not hold {links}"
    e.recompile_material(m); lib.save_loaded_asset(m)


# The lamps of the sports car: its glasses once more, laid over themselves as pure light. P: centimetres in the car, x ahead. Power.x: how dark it is, Power.y: the brake.
CAR = """if (Power.z > 0) return float3(1, .012, .008) * (Power.x * .9 + Power.y * 3.2);   // the round lamps at the back, see below
float3 p = float3(P.x, abs(P.y), P.z);
if (p.x > 100)
{
    // Two round lenses behind the big glass, a line of light in the small one under it.
    if (p.z < 47) return float3(.92, .96, 1) * (Power.x * 7);
    float a = exp(-dot(p.xy - float2(200, 64), p.xy - float2(200, 64)) / 9), b = exp(-dot(p.xy - float2(187, 79), p.xy - float2(187, 79)) / 9);
    return float3(1, .95, .86) * (Power.x * (.05 + 16 * (a + b)));
}
float line_ = p.z > 50 ? 1 : .25;
return float3(1, .012, .008) * (line_ * (Power.x * 1.4 + Power.y * 4.5));"""

def car():
    folder, name = "/Game/Night", "M_CarLamps"
    if lib.does_asset_exist(f"{folder}/{name}"): lib.delete_asset(f"{folder}/{name}")
    m = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, ue.Material, ue.MaterialFactoryNew())
    m.set_editor_property("blend_mode", ue.BlendMode.BLEND_ADDITIVE); m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT); m.set_editor_property("two_sided", True)
    inputs = []
    for letter in ("P", "Power"): k = ue.CustomInput(); k.set_editor_property("input_name", letter); inputs.append(k)
    x = e.create_material_expression(m, ue.MaterialExpressionCustom)
    for a, b in dict(output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3, inputs=inputs, code=CAR, description="CarLamps").items(): x.set_editor_property(a, b)
    power = e.create_material_expression(m, ue.MaterialExpressionVectorParameter); power.set_editor_property("parameter_name", "Power"); power.set_editor_property("default_value", ue.LinearColor(0, 0, 0, 0))
    links = [e.connect_material_expressions(e.create_material_expression(m, ue.MaterialExpressionLocalPosition), "", x, "P"), e.connect_material_expressions(power, "RGBA", x, "Power"), e.connect_material_property(x, "", P.MP_EMISSIVE_COLOR)]
    assert all(links), f"car lamps: a wire did not hold {links}"
    e.recompile_material(m); lib.save_loaded_asset(m)
    # The round lamps at the back have no glass of their own in the model: a flat ball of light lies in each.
    if not lib.does_asset_exist(f"{folder}/TailLamp"): assert lib.duplicate_asset("/Engine/BasicShapes/Sphere", f"{folder}/TailLamp"), "no ball for the lamps at the back"
    lib.save_asset(f"{folder}/TailLamp", only_if_is_dirty=False)

# The sun is the only clock there is: at three degrees over the land nothing shines yet, three degrees under it all does.
NIGHT = "float night = saturate((.055 - S.z) * 9.5); if (night <= 0) return OLD;\n"
HASH = """struct H { float h(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x * 7.31 + p.y); } }; H dice;
"""
# R how smooth: what is as smooth as glass and stands upright is a window. C its own colour, so that frames, curtains and dirt stay to be seen.
ROOMS = HASH + NIGHT + """float pane = smoothstep(.36, .24, R) * step(abs(G.z), .6); if (pane <= 0) return OLD;
float2 room = %s;
float one = dice.h(room), two = dice.h(room + 17.7), three = dice.h(room * 1.7 + 5.1);
// Not everybody is at home, and people go to bed one after the other.
if (one > %s) return OLD;
float3 tone = two < .66 ? float3(1, .58, .25) : two < .95 ? float3(1, .78, .50) : float3(.62, .80, 1);
float3 own = C / max(max(C.r, max(C.g, C.b)), .06);
return OLD + tone * lerp(1, own, .35) * (pane * night * %s * lerp(.35, 1.15, three));"""
# Glass from floor to ceiling on a big building: rooms with walls, floors and a ceiling that is brighter than the carpet. Lit rooms lie side by side in runs along a floor, as offices and
# flats do; each room for itself with a lamp of its own looked like a chess board.
CELLS = HASH + NIGHT + """float pane = smoothstep(.36, .24, R) * step(abs(G.z), .75); if (pane <= 0) return OLD;
float2 way = %s / float2(420, 345), room = floor(way), in_ = frac(way);
float face = dot(floor(W.xy * step(.5, abs(G.xy)) / 2000), float2(3, 7)), level = room.y + face * 11;
float wide = 2 + floor(5 * dice.h(float2(level, 3.3))), run = floor((room.x + floor(9 * dice.h(float2(level, 9.1)))) / wide);
float one = dice.h(float2(run * 1.9, level)), two = dice.h(float2(run * 1.9 + 17.7, level)), three = dice.h(float2(run * 1.7 + 5.1, level)), four = dice.h(room * 2.3 + 9.4);
if (one > %s || four > .86) return OLD;
float3 tone = two < .6 ? float3(1, .60, .28) : two < .93 ? float3(1, .78, .50) : float3(.66, .82, 1);
float walls = smoothstep(0, .05, in_.x) * smoothstep(1, .95, in_.x) * smoothstep(.02, .14, in_.y) * smoothstep(1, .94, in_.y);
float lamp = exp(-(in_.y - .86) * (in_.y - .86) * 156) * (.5 + .5 * cos((in_.x - .5) * 18.85)), drapes = four > .5 ? lerp(1, .5, smoothstep(.20, .32, abs(in_.x - .5))) : 1;
float3 own = C / max(max(C.r, max(C.g, C.b)), .06);
return OLD + tone * lerp(1, own, .35) * (pane * night * %s * walls * drapes * (lerp(.16, .62, in_.y * in_.y) + .7 * lamp) * lerp(.16, .85, three * three) * lerp(.75, 1.1, frac(four * 7)));"""
# A mall, a station, a sports hall: one big room behind all of its glass. It glows from inside, most under the ceiling of each storey, and nobody puts the light out.
HALL = NIGHT + """float pane = smoothstep(.40, .26, R) * step(abs(G.z), .93); if (pane <= 0) return OLD;
float storey = frac(W.z / 520), wide = .82 + .18 * sin(dot(W.xy, float2(.0021, .0017))) * sin(dot(W.xy, float2(-.0009, .0013)));
float3 own = C / max(max(C.r, max(C.g, C.b)), .06);
return OLD + lerp(float3(1, .70, .40), float3(1, .82, .60), storey) * lerp(1, own, .15) * (pane * night * wide * lerp(.20, .52, smoothstep(.0, .95, storey)));"""
HALLS = "MayMetro|XetaiMetro|NizamiMetro|DenizMall|GanjlikMall|PortBakuMall|CrescentMall|MallTwentyEight|ConventionCentre|StationHall|RailwayStation|SeaPort|AquaticsCentre|GymnasticsArena|HeydarCenter|HeydarPalace|MirvariCafe|GreenTheatre|CarpetMuseum|MughamCentre|HarbourHall\\w+|AirportTerminal|DernegulMetro\\w*|KorogluMetro|OlympicStadium|BahramovStadium|BakuCircus|StoneMuseum|HeydarSportsComplex|MuseumCentre|DramaTheatre|OperaTheatre|KhataiMall|GreenBazaar|FanHall|WeddingPalace|FillingStation\\d+"
ALONG = "float2(abs(G.x) > abs(G.y) ? W.y : W.x, W.z)"
WHERE = {
    # A copy is one bay of one floor: its whole window is one room.
    "bay": "float2(floor(I * 8191), floor(I * 131071) * .37)",
    # The pictures of far walls hold one bay of one floor each; the paint of the house tells houses apart.
    "far": "floor(UV + .001) + floor(V.rg * 251)",
    # Big buildings in one piece: rooms of three metres.
    "cell": "floor(" + ALONG + " / float2(330, 345)) + floor(W.xy * step(.5, abs(G.xy)) / 2000)",
}
# The famous buildings are lit from below, warm, as in Baku every evening. P: where in the building, centimetres.
FLOOD = NIGHT + "return OLD + C * float3(1, .70, .40) * (night * saturate(1.05 - abs(G.z) * 1.4) * (.10 + .72 * exp(-max(P.z, 0) / 1100)));"
# The Flame Towers burn: 14 seconds of flames, then the flag, then water running down, as on their real screens.
# The flag on their screens: cloth in slow big folds, with light and shade of its own (baku-buildings/flame-towers/flag-show.hlsl).
SHOW = """struct Cloth { float3 at(float3 where, float tall, float spin, float time) {
const float turn = 6.2831853f;
const float z = saturate(where.z/tall);
// The folds: height of the cloth here, a little further round, a little higher up. Big folds lean and overtake each other, so no two are alike.
float h[3];
for (int i = 0; i < 3; i++)
{
    const float a = spin + (i == 1 ? .02f : 0.f);
    const float y = z + (i == 2 ? .006f : 0.f);
    const float slow = sin(a - y*2.1f + time*.13f);
    const float big = a*2.f + y*3.2f - time*.62f + slow*.9f;
    const float mid = a*3.f - y*4.3f - time*.95f + sin(big)*.8f + 1.7f;
    const float small = a*7.f + y*9.f - time*1.9f + sin(mid)*1.3f;
    const float swell = .72f + .28f*sin(time*.37f + a + slow);                // the wind swells and drops
    h[i] = (sin(big + .45f*sin(big)) + .48f*sin(mid + .35f*sin(mid)) + .10f*sin(small))*swell;
}
const float side = (h[1] - h[0])/.02f;                                     // how the cloth leans round the tower, and upwards
const float rise = (h[2] - h[0])/.006f;
// Light from one side and a little from above: each fold has a bright and a dark flank, the hollows are darker, a thin gleam runs along the crests.
const float3 n = normalize(float3(-side*.42f, -rise*.10f, 1.f));
const float lit = saturate(dot(n, normalize(float3(.62f, .34f, .71f))));
const float hollow = smoothstep(-1.5f, .6f, h[0]);
const float light = (.13f + .87f*lit*lit)*(.55f + .45f*hollow);
const float gleam = pow(lit, 24.f)*.16f;
// The picture lies on the cloth, so it moves with the folds. Blue on top, red, green; the edges as sharp as rows of lamps allow (one floor).
const float v = z + h[0]*.026f + side*.006f;
const float soft = 180.f/tall;
const float3 blue = float3(.0f, .31f, .78f);
const float3 red = float3(.86f, .01f, .035f);
const float3 green = float3(.0f, .44f, .10f);
float3 c = lerp(green, red, smoothstep(-soft, soft, v - .3333f));
c = lerp(c, blue, smoothstep(-soft, soft, v - .6667f));
// Crescent and star, white, in the middle of the red: three times round the tower, so one is always in sight. They run slowly with the cloth, once round in three minutes.
const float third = turn/3.f;
const float u = spin - time*turn/180.f + h[0]*.045f + side*.012f;
const float x = (u/third - floor(u/third) - .5f)*third*.105f;              // share of the height: the tower is about a fifth of its height across
const float y0 = v - .5f;
const float moon = min(smoothstep(-soft, soft, .070f - length(float2(x + .018f, y0))), smoothstep(-soft, soft, length(float2(x + .003f, y0)) - .058f));
const float2 s = float2(x - .042f, y0);
const float away = length(s);
const float part = turn/8.f;
const float around = atan2(s.y, s.x) + part*.5f;
const float ray = abs(around - floor(around/part)*part - part*.5f);        // 0 in a point of the star, part/2 between two
const float edge = .034f*.017f*sin(part*.5f)/(.017f*sin(part*.5f - ray) + .034f*sin(ray));
const float star = smoothstep(-soft, soft, edge - away);
c = lerp(c, float3(.92f, .92f, .92f), max(moon, star));
return saturate(c*light*1.25f + float3(gleam, gleam, gleam));
} }; Cloth cloth;
"""
FLAMES = SHOW + """struct F { float h(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
float n(float2 p) { float2 i = floor(p), f = p - i; f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + 1), f.x), f.y); } }; F f;
""" + NIGHT + """float3 p = P / 100; float up = saturate(p.z / 165), side = atan2(p.y, p.x), turn = frac(T / 42) * 3, into = frac(turn);
float2 q = float2(side * 5, p.z / 11 - T * 1.5);
float fire = saturate(f.n(q) * .95 + f.n(q * 2.3 + 7) * .55 - up * .75 + .08);
float3 flames = lerp(float3(1, .07, .005), float3(1, .42, .04), saturate(fire * 1.5 - .35)) * fire * 1.5;
float3 flag = cloth.at(P, 16500.f, side, T) * 1.35;
float3 water = float3(.02, .25, .85) * (.25 + 1.1 * pow(f.n(float2(side * 9, p.z / 16 + T * 1.1)), 3));
float3 show = turn < 1 ? flames : turn < 2 ? flag : water, next = turn < 1 ? flag : turn < 2 ? water : flames;
return OLD + lerp(show, next, smoothstep(.93, 1, into)) * night * %s;"""
LAMP = NIGHT + "return OLD + lerp(float3(1, .68, .36), C, %s) * night * %s;"

PINS = ("OLD", "C", "R", "W", "G", "I", "UV", "V", "S", "P", "T")
def shine(m, code, name):
    """Adds light of its own to a material, after what it shone with before."""
    old = e.get_material_property_input_node(m, P.MP_EMISSIVE_COLOR)
    if isinstance(old, ue.MaterialExpressionCustom) and old.get_editor_property("description") == "Evening":
        if old.get_editor_property("code") == code: return
        if len(old.get_editor_property("inputs")) == len(PINS):
            old.set_editor_property("code", code); e.recompile_material(m); lib.save_loaded_asset(m); return
        # Made by an older version of this file, with fewer wires: a new one takes its place, on what the material shone with before.
        before = e.get_inputs_for_material_expression(m, old)[0]
        e.connect_material_property(before, "", P.MP_EMISSIVE_COLOR); e.delete_material_expression(m, old)
    links = []
    def node(cls, **props):
        n = e.create_material_expression(m, cls)
        for a, b in props.items(): n.set_editor_property(a, b)
        return n
    def given(which, otherwise):
        a = e.get_material_property_input_node(m, which)
        return (a, e.get_material_property_input_node_output_name(m, which)) if a else (otherwise(), "")
    black = lambda: node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(0, 0, 0, 1))
    place = node(ue.MaterialExpressionTruncateLWC); links.append(e.connect_material_expressions(node(ue.MaterialExpressionWorldPosition), "", place, ""))
    pins = [("OLD", *given(P.MP_EMISSIVE_COLOR, black)), ("C", *given(P.MP_BASE_COLOR, lambda: node(ue.MaterialExpressionConstant3Vector, constant=ue.LinearColor(1, 1, 1, 1)))),
        ("R", *given(P.MP_ROUGHNESS, lambda: node(ue.MaterialExpressionConstant, r=.5))), ("W", place, ""), ("G", node(ue.MaterialExpressionVertexNormalWS), ""), ("I", node(ue.MaterialExpressionPerInstanceRandom), ""),
        ("UV", node(ue.MaterialExpressionTextureCoordinate), ""), ("V", node(ue.MaterialExpressionVertexColor), ""), ("S", node(ue.MaterialExpressionSkyAtmosphereLightDirection), ""),
        ("P", node(ue.MaterialExpressionLocalPosition), ""), ("T", node(ue.MaterialExpressionTime), "")]
    assert tuple(p[0] for p in pins) == PINS
    inputs = []
    for letter in PINS: k = ue.CustomInput(); k.set_editor_property("input_name", letter); inputs.append(k)
    x = node(ue.MaterialExpressionCustom, output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3, inputs=inputs, code=code, description="Evening")
    for letter, a, out in pins: links.append(e.connect_material_expressions(a, out, x, letter))
    links.append(e.connect_material_property(x, "", P.MP_EMISSIVE_COLOR))
    assert all(links), f"evening of {name}: a wire did not hold {[p[0] for p, ok in zip(pins, links[1:]) if not ok]}"
    e.recompile_material(m); lib.save_loaded_asset(m)

# Which material gets what, by its name; the first that fits counts. Rooms: where one room ends, how many are lit, how strong.
RULES = [
    (r"^Flame(North|South|West)/(Glass|Led)$", FLAMES % "1.6"),
    # A kiosk is lit from inside: its lamps, its name, its posters and the goods behind the panes.
    (r"^Kiosk\w+/KioskLamp$", LAMP % (".5", "5.0")), (r"^Kiosk\w+/Kiosk(Sign|Poster|Inside|GoodsInside)$", LAMP % ("1.0", ".6")),
    (r"(Ads|Print|Screen|Light(Red|Amber|Green|Go|Stop|Strip|Count)|Glow(Red|Amber|Green|Sign)|Flag|leaf|bark|Water|Sea)[^/]*$", None),
    (r"Fluted.?diffuser|LampGlass|LightBowl|HeroGlobe|^Globe$", LAMP % (".25", "5.0")),
    (r"GlowLamp|GlowQuay|^Lamp$|HeroLamp|^Light$", LAMP % (".5", "7.0")),
    (r"^(" + HALLS + r")/.*(Glass|Glazing|Pane$|HeroLit|^Lit$)", HALL),
    (r"ShopGlass|ShopsFinish|HeroShop|StreetGlass", ROOMS % (WHERE["cell"], ".93", "1.5")),
    (r"^M_Wall(?!Glass)", ROOMS % (WHERE["far"], ".42", ".95")),
    (r"^M_WallGlass", CELLS % (ALONG, ".27", ".8")),
    (r"GlowPane|^Window$|Nizami_Glazing|GlassFinish|(Soviet|Stalin|Yard|Tower|OldCity|Bays|Panel|Shop).*Finish", ROOMS % (WHERE["bay"], ".42", ".95")),
    (r"Glass|Glazing|Pane$|Skinglass|HeroLit|^Lit$", CELLS % (ALONG, ".27", ".85")),
]

def painted():
    """Every material of the city with the name its model gave it: Unreal knows those of a kit only as MA_0, MA_1, ..."""
    for a in lib.list_assets("/Game/City", recursive=False):
        name = a.split("/")[-1].split(".")[0]
        if name.startswith("M_"): yield name, a
    with open(os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_content_dir()), "City/loaded.json")) as f: files = sorted(k for k in json.load(f) if k.startswith("art/") and k.endswith(".glb"))
    for file in files:
        folder = "/Game/City/Kits/" + os.path.splitext(os.path.basename(file))[0]
        if not os.path.exists(os.path.join(ROOT, file)): ue.log_error(f"NIGHT: {file} is in the city and not on the disk"); continue
        with open(os.path.join(ROOT, file), "rb") as f: info = json.loads(f.read(struct.unpack("<I", f.read(20)[12:16])[0]))
        for k, g in enumerate(info.get("materials", [])):
            if lib.does_asset_exist(f"{folder}/MA_{k}"): yield os.path.basename(folder) + "/" + g.get("name", ""), f"{folder}/MA_{k}"

def evening():
    done, left = {}, set()
    with open(os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_content_dir()), "City/loaded.json")) as f:
        famous = {os.path.splitext(os.path.basename(k))[0] for k in json.load(f) if re.match(r"art/(heroes|southsea)/", k) and not k.endswith("Hit.glb")} - {"LaneKit"}   # the houses of the lanes are homes, no lamp in the ground lights their walls
    for name, path in painted():
        for k, (words, code) in enumerate(RULES):
            if re.search(words, name if "/" in words else name.split("/")[-1]):
                if code: shine(lib.load_asset(path), code, name); done[k] = done.get(k, 0) + 1
                break
        else:
            # The stone, plaster and metal of a building with a name. What lies on the ground or grows stays dark.
            if name.split("/")[0] in famous and not re.search(r"Dark|Black|Glow|Grass|Lawn|Leaf|Leaves|Pave|Floor|Step|Pool|Rock|Landscape|Earth|Hedge|Hall|Hit|Crystal|Asphalt|Road|Trunk|Bark|Bulb|Foam|Jet", name.split("/")[-1]):
                shine(lib.load_asset(path), FLOOD, name); done["flood"] = done.get("flood", 0) + 1
            else: left.add(name.split("/")[-1])
    # Unreal hides print() from its output, so the answer goes to a file.
    with open(os.path.join(ROOT, "target/unreal-night.txt"), "w") as f: f.write(f"{sum(done.values())} materials shine at night {done}; the others: {' '.join(sorted(left))}\nNIGHT OK\n")

make()
car()
evening()
