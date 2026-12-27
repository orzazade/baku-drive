# Runs inside Unreal: joins our player to Epic's walking (Game Animation Sample). PLAYER = Player.glb of art/people/people.py with "bones". Epic's figure walks, unseen; ours hangs on it and does
# the same with its own bones; Epic's blueprint gets our ABakuWalker as its parent, which knows the city (the car door, the water). All goes to /Game/Walking. Ends with WALKING OK.
import os, traceback
import unreal as ue
lib, e, B, P = ue.EditorAssetLibrary, ue.MaterialEditingLibrary, ue.BlueprintEditorLibrary, ue.MaterialProperty; tools = ue.AssetToolsHelpers.get_asset_tools(); top = "/Game/Walking"; told = []
def say(*a): told.append(" ".join(map(str, a))); ue.log("WALKING " + told[-1])
def keep(x): assert lib.save_loaded_asset(x, only_if_is_dirty=False), f"not saved: {x}"    # a change from here does not mark a thing as changed

def player():
    t = ue.AssetImportTask(); t.filename = os.environ["PLAYER"]; t.destination_path = top; t.destination_name = "Player"; t.automated = True; t.replace_existing = True; t.save = False
    p = ue.InterchangeGenericAssetsPipeline(); p.material_pipeline.set_editor_property("import_materials", False); p.material_pipeline.texture_pipeline.set_editor_property("import_textures", False)
    p.animation_pipeline.set_editor_property("import_animations", False); p.mesh_pipeline.set_editor_property("import_static_meshes", False); p.mesh_pipeline.set_editor_property("create_physics_asset", False)
    how = ue.InterchangePipelineStackOverride(); how.add_pipeline(p); t.options = how; tools.import_asset_tasks([t])
    man = lib.load_asset(top + "/Player"); assert isinstance(man, ue.SkeletalMesh), "no body with bones came in"
    # His paint: the root of the colour is in the points, the face is in the picture all people share.
    m = tools.create_asset("M_Player", top, ue.Material, ue.MaterialFactoryNew()); node = lambda cls: e.create_material_expression(m, cls)
    c, f, n, r, s = node(ue.MaterialExpressionVertexColor), node(ue.MaterialExpressionTextureSample), node(ue.MaterialExpressionCustom), node(ue.MaterialExpressionConstant), node(ue.MaterialExpressionConstant); pins = []
    for letter in "CF": i = ue.CustomInput(); i.set_editor_property("input_name", letter); pins.append(i)
    f.set_editor_property("texture", lib.load_asset("/Game/People/T_Faces")); n.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT3); n.set_editor_property("inputs", pins); n.set_editor_property("code", "return C * C * F;")
    r.set_editor_property("r", .78); s.set_editor_property("r", .3)
    wires = [e.connect_material_expressions(c, "", n, "C"), e.connect_material_expressions(f, "RGB", n, "F"), e.connect_material_property(n, "", P.MP_BASE_COLOR), e.connect_material_property(r, "", P.MP_ROUGHNESS), e.connect_material_property(s, "", P.MP_SPECULAR)]
    assert all(wires), f"wires that did not hold: {wires}"; m.set_editor_property("used_with_skeletal_mesh", True); e.recompile_material(m); keep(m)
    slots = [x for x in man.get_editor_property("materials")]
    for x in slots: x.set_editor_property("material_interface", m)
    man.set_editor_property("materials", slots); keep(man); keep(man.get_editor_property("skeleton")); say("his body:", round(man.get_bounds().box_extent.z * 2), "cm high"); return man

def way(man):
    """Which bone of Epic's figure moves which of his."""
    rig = tools.create_asset("IK_Player", top, ue.IKRigDefinition, ue.IKRigDefinitionFactory()); c = ue.IKRigController.get_controller(rig); c.set_skeletal_mesh(man)
    assert c.apply_auto_generated_retarget_definition() and c.apply_auto_fbik(), "Unreal does not know these bones"; keep(rig)
    r = tools.create_asset("RTG_Player", top, ue.IKRetargeter, ue.IKRetargetFactory()); w = ue.IKRetargeterController.get_controller(r); S, T = ue.RetargetSourceOrTarget.SOURCE, ue.RetargetSourceOrTarget.TARGET
    his = lib.load_asset("/Game/Characters/UEFN_Mannequin/Rigs/IK_UEFN_Mannequin"); w.set_ik_rig(S, his); w.set_ik_rig(T, rig)
    if not w.get_num_retarget_ops(): w.add_default_ops()
    # As in Epic's own joiners: the feet stand where the feet of the hidden figure stand, and a foot on the ground does not slide. Epic's blueprint asks for the first two by name.
    run = next(str(w.get_op_name(i)) for i in range(w.get_num_retarget_ops()) if isinstance(w.get_op_controller(i), ue.IKRetargetRunIKRigController))
    for kind in ("BlendToSource", "OffsetGoals", "SpeedPlanting"):
        i = w.add_retarget_op(f"/Script/IKRig.IKRetarget{kind}Op"); assert i >= 0, f"no step {kind}"; name = w.get_op_name(i); assert w.set_parent_op_by_name(name, run), name; w.run_op_initial_setup(w.get_index_of_op_by_name(name))
    w.assign_ik_rig_to_all_ops(S, his); w.assign_ik_rig_to_all_ops(T, rig); w.auto_map_chains(ue.AutoMapChainType.FUZZY, True); w.auto_align_all_bones(T); feet = 0
    for i in range(w.get_num_retarget_ops()):
        k = w.get_op_controller(i)
        if isinstance(k, ue.IKRetargetBlendToSourceController):
            how = k.get_settings(); rows = [x for x in how.get_editor_property("chains")]
            for x in rows:
                x.set_editor_property("apply_pelvis_offset", 1.)
                if str(x.get_editor_property("target_chain_name")).endswith("Leg"): x.set_editor_property("blend_to_source", 1.); feet += 1
            how.set_editor_property("chains", rows); k.set_settings(how); assert k.get_settings().export_text().count("BlendToSource=1.0") == 2, k.get_settings().export_text()
    assert feet == 2, f"{feet} feet"; keep(r)
    names = [x.get_editor_property("chain_name") for x in c.get_retarget_chains()]; alone = [str(n) for n in names if str(w.get_source_chain(n)) in ("", "None")]
    assert len(names) > 20 and not alone, f"{len(names)} chains of bones, without a partner: {alone}"; say(len(names), "chains of bones, each has its partner"); say("steps:", ", ".join(str(w.get_op_name(i)) for i in range(w.get_num_retarget_ops()))); return r

def follow(r):
    a = lib.duplicate_asset("/Game/Blueprints/RetargetedCharacters/ABP_GenericRetarget", top + "/ABP_Player"); d = ue.get_default_object(a.generated_class())
    d.set_editor_property("IKRetargeter_Map", {"Player": r}); d.set_editor_property("IKRetargeter", r); B.compile_blueprint(a); keep(a)
    assert list(ue.get_default_object(a.generated_class()).get_editor_property("IKRetargeter_Map").values()) == [r], "the way to his bones did not stay"

def walker():
    bp = lib.load_asset("/Game/Blueprints/SandboxCharacter_CMC"); s = ue.get_engine_subsystem(ue.SubobjectDataSubsystem); F = ue.SubobjectDataBlueprintFunctionLibrary
    parts = lambda: {str(F.get_variable_name(F.get_data(h))): h for h in s.k2_gather_subobject_data_for_blueprint(bp)}; root = s.k2_gather_subobject_data_for_blueprint(bp)[0]
    for n in ("VisualOverride", "BP_VisualOverrideManager"): s.delete_subobjects(root, [parts()[n]], bp)    # they put Epic's other figures on
    B.reparent_blueprint(bp, ue.load_class(None, "/Script/BakuDrive.BakuWalker")); B.compile_blueprint(bp); keep(bp); left = parts()
    assert "VisualOverride" not in left and B.get_blueprint_parent_class(bp).get_name() == "BakuWalker", (list(left), B.get_blueprint_parent_class(bp))
    # The game looks for this one: with /Game/Walking all that Epic's player needs is packed.
    child = B.create_blueprint_asset_with_parent(top + "/BP_Walker", bp.generated_class()); B.compile_blueprint(child); keep(child); say("the walker has", len(left), "parts")

def arrows():
    """In the sample the arrow keys walk by the compass. Here they do what W A S D do."""
    m = lib.load_asset("/Game/Input/IMC_Sandbox"); all_ = m.get_editor_property("default_key_mappings"); rows = [x for x in all_.get_editor_property("mappings")]; go = lib.load_asset("/Game/Input/IA_Move"); n = 0
    for x in rows:
        if x.get_editor_property("action") and x.get_editor_property("action").get_name() == "IA_Move_WorldSpace": x.set_editor_property("action", go); n += 1
    assert n == 4, f"{n} arrow keys"; all_.set_editor_property("mappings", rows); m.set_editor_property("default_key_mappings", all_); keep(m)
    now = [x.get_editor_property("action").get_name() for x in m.get_editor_property("default_key_mappings").get_editor_property("mappings") if x.get_editor_property("action")]; assert now.count("IA_Move") == 9 and "IA_Move_WorldSpace" not in now, now

try:
    follow(way(player())); walker(); arrows(); say(len(lib.list_assets(top)), "things in", top); end = "WALKING OK"
except Exception: end = traceback.format_exc() + "WALKING FAILED"
open(os.environ["WALKING_ANSWER"], "w").write("\n".join(told + [end]) + "\n")
