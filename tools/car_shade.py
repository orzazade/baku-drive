"""Lays a dark patch under every car of a .glb: in the shade of a house nothing else tells the eye that the wheels touch the road.
python3 tools/car_shade.py art/cars/Cars.glb      a second run changes nothing. tools/heroes.zsh calls it, tools/unreal_city.py gives "Shade" its paint."""
import json, struct, sys

path = sys.argv[1]
raw = open(path, "rb").read()
size = struct.unpack_from("<I", raw, 12)[0]
doc, blob = json.loads(raw[20:20 + size]), bytearray(raw[28 + size:28 + size + struct.unpack_from("<I", raw, 20 + size)[0]])
if any(m["name"] == "Shade" for m in doc["materials"]): print("the cars have their shade already"); sys.exit()
doc["materials"].append({"name": "Shade", "pbrMetallicRoughness": {"baseColorFactor": [0, 0, 0, 1]}})


def save(rows, kind, code, target):
    blob.extend(bytes(-len(blob) % 4))
    data = b"".join(struct.pack("<%d%s" % (len(r), code), *r) for r in rows)
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target}); blob.extend(data)
    a = {"bufferView": len(doc["bufferViews"]) - 1, "componentType": {"f": 5126, "H": 5123}[code], "count": len(rows), "type": kind}
    if code == "f": a.update(min=[min(r[k] for r in rows) for k in range(len(rows[0]))], max=[max(r[k] for r in rows) for k in range(len(rows[0]))])
    doc["accessors"].append(a)
    return len(doc["accessors"]) - 1


for mesh in doc["meshes"]:
    ends = [doc["accessors"][p["attributes"]["POSITION"]] for p in mesh["primitives"]]
    lo, hi = [min(a["min"][k] for a in ends) for k in range(3)], [max(a["max"][k] for a in ends) for k in range(3)]
    # As long and as wide as the car with its mirrors, so its size stays what cars.json says; a finger over the road.
    corners = [(lo[0], .015, hi[2]), (hi[0], .015, hi[2]), (hi[0], .015, lo[2]), (lo[0], .015, lo[2])]
    at = {"POSITION": save(corners, "VEC3", "f", 34962), "NORMAL": save([(0, 1, 0)] * 4, "VEC3", "f", 34962), "TEXCOORD_0": save([(0, 1), (1, 1), (1, 0), (0, 0)], "VEC2", "f", 34962)}
    mesh["primitives"].append({"attributes": at, "indices": save([(k,) for k in (0, 1, 2, 0, 2, 3)], "SCALAR", "H", 34963), "material": len(doc["materials"]) - 1})
doc["buffers"][0]["byteLength"] = len(blob)
js = json.dumps(doc, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); blob += bytes(-len(blob) % 4)
open(path, "wb").write(struct.pack("<4sIII4s", b"glTF", 2, 28 + len(js) + len(blob), len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
print("a dark patch under", len(doc["meshes"]), "cars")
