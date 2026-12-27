"""What the city in Unreal was made from: a mark for each file that is in. Used inside Unreal by unreal_city.py, and before it by itself:
python3 tools/unreal_known.py   (with BAKU_ROOT, BAKU_PROJECT, BAKU_ONLY as in unreal-city.zsh)
takes the tiles that changed or are gone out of the project's folder. Unreal needs a second for each to do the same, 15 minutes for a new map."""
import glob, hashlib, json, os, shutil, struct, sys
root, only = os.environ["BAKU_ROOT"], os.environ.get("BAKU_ONLY", "")
src, content = os.path.join(root, "target/city"), os.path.join(os.environ["BAKU_PROJECT"], "Content/City")
# Counts up when the way a file goes in changes, so all files of that kind go in again.
WAY = {"tile": 8, "kit": 6, "sheet": 1}
memory = os.path.join(content, "loaded.json")
loaded = json.load(open(memory)) if os.path.exists(memory) else {}
def mark(path, kind):
    note = path + ".mark"
    if os.path.exists(note):
        # A note cut short by a full disk is no note.
        try:
            with open(note) as f: small = json.load(f)
        except ValueError: small = {"bytes": -1}
        # A new file of the same name has another length: then the note is an old one.
        if small["bytes"] == os.path.getsize(path): return small["mark"]
    with open(path, "rb") as f: return f"{WAY[kind]}:{hashlib.md5(f.read()).hexdigest()}"
def remember(path, m):
    """Notes what is in now; without a mark, that it is gone. Written beside and moved in place, so a stop in the middle leaves no half file."""
    if m: loaded[os.path.relpath(path, root)] = m
    else: loaded.pop(os.path.relpath(path, root), None)
    with open(memory + ".new", "w") as f: json.dump(loaded, f)
    os.replace(memory + ".new", memory)
def shrink(path, m):
    """The shapes of this file are in the city: only its list of names stays, that is all the later steps read. Together the files are 13 GB, and the disk was nearly full of them."""
    with open(path, "rb") as f: keep = 20 + struct.unpack("<I", f.read(20)[12:16])[0]
    if os.path.getsize(path) <= keep: return
    with open(path + ".mark.new", "w") as f: json.dump({"bytes": keep, "mark": m}, f)
    os.replace(path + ".mark.new", path + ".mark")
    os.truncate(path, keep)
def noted(path, m): return loaded.get(os.path.relpath(path, root)) == m
def name_of(path): return os.path.splitext(os.path.basename(path))[0]
def tiles():
    """Ground, streets and walls: one file per 500 m, cut so that only the changed ones load again."""
    return sorted(glob.glob(os.path.join(src, f"tile_{only}*.glb")) + glob.glob(os.path.join(src, f"skin_{only}*.glb"))) + [os.path.join(src, "far.glb")]

if __name__ == "__main__" and sys.argv[1:2] == ["list"]:
    # Before the city is made: the tiles that lie in the game, so the maker does not write them again.
    here = os.path.join(content, "Tiles")
    marks = {name_of(f): m for f, m in loaded.items() if f.startswith("target/city/") and m.startswith(f"{WAY['tile']}:") and os.path.isdir(os.path.join(here, name_of(f)))}
    with open(sys.argv[2], "w") as f: json.dump(marks, f)
    print(f"{len(marks)} tiles lie in the game")
elif __name__ == "__main__":
    here, stay = os.path.join(content, "Tiles"), {name_of(f): f for f in tiles()}
    gone = [d for d in (os.listdir(here) if os.path.isdir(here) else []) if (d in stay and not noted(stay[d], mark(stay[d], "tile"))) or (d not in stay and not only)]
    for d in gone:
        remember(os.path.join(src, d + ".glb"), None)
        for where in (here, os.path.join(content, "Hits")): shutil.rmtree(os.path.join(where, d), ignore_errors=where != here)
    # Not in a trial of a few tiles: the next one may want the files whole.
    if not only:
        for d, path in stay.items():
            if noted(path, mark(path, "tile")) and os.path.isdir(os.path.join(here, d)): shrink(path, mark(path, "tile"))
    print(f"{len(gone)} old tiles taken out, {len(stay)} files make the city")
