"""Things that only the film needs (art/film): the father's map as a sheet of paper, /Game/Night/Paper. Run inside Unreal by tools/unreal-night.zsh when target/film/paper is there. Answer in target/unreal-film.txt."""
import os
import unreal as ue
ROOT = os.environ["BAKU_ROOT"]; HOME = "/Game/Night"; FROM = ROOT + "/target/film/paper"
e, lib, P = ue.MaterialEditingLibrary, ue.EditorAssetLibrary, ue.MaterialProperty
def bring(file, name):
    t = ue.AssetImportTask(); t.filename = f"{FROM}/{file}"; t.destination_path = HOME; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); a = lib.load_asset(f"{HOME}/{name}"); assert a, f"no {name}"; return a
page = bring("paper.png", "T_Paper")
page.set_editor_property("power_of_two_mode", ue.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO); page.set_editor_property("never_stream", True); page.set_editor_property("lod_group", ue.TextureGroup.TEXTUREGROUP_UI)
if lib.does_asset_exist(f"{HOME}/M_Paper"): m = lib.load_asset(f"{HOME}/M_Paper"); e.delete_all_material_expressions(m)
else: m = ue.AssetToolsHelpers.get_asset_tools().create_asset("M_Paper", HOME, ue.Material, ue.MaterialFactoryNew())
m.set_editor_property("two_sided", True)
t = e.create_material_expression(m, ue.MaterialExpressionTextureSample); t.set_editor_property("texture", page); e.connect_material_property(t, "RGB", P.MP_BASE_COLOR)
r = e.create_material_expression(m, ue.MaterialExpressionConstant); r.set_editor_property("r", .82); e.connect_material_property(r, "", P.MP_ROUGHNESS)
e.recompile_material(m)
s = bring("Paper.fbx", "Paper"); s.set_material(0, m)
box = s.get_bounding_box(); size = [round(b - a, 1) for a, b in zip(box.min.to_tuple(), box.max.to_tuple())]
for a in ("T_Paper", "M_Paper", "Paper"): lib.save_asset(f"{HOME}/{a}", only_if_is_dirty=False)
open(ROOT + "/target/unreal-film.txt", "w").write(f"FILM OK paper {size} cm, page {page.blueprint_get_size_x()} x {page.blueprint_get_size_y()}\n")
