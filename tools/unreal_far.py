"""Buildings with a name keep their surface when seen from far away. Their walls are thousands of loose plates; without this the engine drops each plate as it gets
smaller than a dot, and from over the bay the Flame Towers were gone. The load of the city does it for new models (tools/unreal_city.py), this for those already in.
Answer in target/unreal-far.txt."""
import json, os
import unreal as ue
ROOT = os.environ["BAKU_ROOT"]; KEEP = ue.NaniteShapePreservation.PRESERVE_AREA
lib = ue.EditorAssetLibrary
names = sorted({os.path.basename(p)[:-4] for p in json.load(open(os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_content_dir()), "City/loaded.json"))) if p.startswith("art/heroes/") and not p.endswith("Hit.glb")})
new = kept = 0; none = []
for name in names:
    meshes = [a for a in (lib.load_asset(p) for p in lib.list_assets(f"/Game/City/Kits/{name}", recursive=True) if "/MA_" not in p and "/T_" not in p) if isinstance(a, ue.StaticMesh)]
    if not meshes: none.append(name)
    for m in meshes:
        n = m.get_editor_property("nanite_settings").copy()
        if not n.get_editor_property("enabled") or n.get_editor_property("shape_preservation") == KEEP: kept += 1; continue
        n.set_editor_property("shape_preservation", KEEP); m.set_editor_property("nanite_settings", n); lib.save_loaded_asset(m); new += 1
    ue.SystemLibrary.collect_garbage()
with open(os.path.join(ROOT, "target/unreal-far.txt"), "w") as f: f.write(f"{len(names)} buildings: {new} meshes changed, {kept} were right; no mesh in {none}\nFAR OK\n")
