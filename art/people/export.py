"""Takes the parts of people that figures.py names, and how they walk, out of Epic's City Sample Crowds, as files for Blender. Runs inside Unreal, see tools/people.zsh.
PEOPLE_OUT says where the files go. City Sample belongs to Epic and may only be used with Unreal: nothing that comes out of here goes into the open part of the project."""
import os, sys, time
import unreal as ue
here = os.environ.get("PEOPLE_HERE") or os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from figures import FIGURES
out = os.environ["PEOPLE_OUT"]; os.makedirs(out, exist_ok=True); start = time.time(); lib = ue.EditorAssetLibrary
wanted = {"FaceColorAtlas"}
for f in FIGURES: wanted |= {f["body"], f["top"], f["bottom"], f["shoes"], f["face"], *f["hair"], *f["clips"].values()}
# To look at a movement before a figure gets it: PEOPLE_MORE="name name".
wanted |= set(os.environ.get("PEOPLE_MORE", "").split())
paths = {}
for top in ("/Game/CitySampleCrowd/Character", "/Game/Characters/Mannequins"):
    if not lib.does_directory_exist(top): continue
    for one in lib.list_assets(top, recursive=True):
        path = one.split(".")[0]; paths.setdefault(path.split("/")[-1], path)
def most(name):
    """How many points a part may have: a person on the pavement is some 4000 points in all."""
    return 2600 if "FaceMesh" in name else 1500 if any(x in name for x in ("jeans", "slacks", "skirt")) else 900 if any(x in name for x in ("loafers", "oxfords", "Flats")) else 2000
done, bad = 0, sorted(wanted - set(paths)); sub = ue.get_editor_subsystem(ue.SkeletalMeshEditorSubsystem)
for name in sorted(wanted & set(paths)):
    thing = lib.load_asset(paths[name]); kind = ".png" if isinstance(thing, ue.Texture) else ".glb" if isinstance(thing, ue.SkeletalMesh) else ".fbx"; file = os.path.join(out, name + kind)
    # What an earlier run took out is there still; a file cut short is under a kilobyte.
    if os.path.exists(file) and os.path.getsize(file) > 1000: done += 1; continue
    if kind == ".glb":
        # The FBX way falls over some of the bodies (5.8.4: "Array index out of bounds"). This one also takes the level of detail that is asked for.
        n = sub.get_lod_count(thing); level = next((i for i in range(n) if sub.get_num_verts(thing, i) <= most(name)), n - 1)
        o = ue.GLTFExportOptions(); o.set_editor_property("default_level_of_detail", level); o.set_editor_property("export_vertex_skin_weights", True)
        o.set_editor_property("bake_material_inputs", ue.GLTFMaterialBakeMode.DISABLED); o.set_editor_property("texture_image_format", ue.GLTFTextureImageFormat.NONE)
        good = bool(ue.GLTFExporter.export_to_gltf(thing, file, o, set()))
    else:
        task = ue.AssetExportTask(); task.object = thing; task.automated = True; task.prompt = False; task.replace_identical = True; task.filename = file
        if kind == ".fbx": o = ue.FbxExportOption(); o.set_editor_property("level_of_detail", False); o.set_editor_property("collision", False); o.set_editor_property("export_morph_targets", False); o.set_editor_property("vertex_color", True); task.options = o
        good = ue.Exporter.run_asset_export_task(task)
    if good: done += 1
    else: bad.append(name)
open(os.path.join(out, "answer.txt"), "w").write(f"{done} files, {len(bad)} not: {bad}\nPEOPLE {'OK' if not bad else 'FAILED'}\n")
