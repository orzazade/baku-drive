"""Lays the paving of the Seaside Boulevard (baku-buildings, promenade/textures) into art/surfaces/quay_paving as the other grounds are: diff, nor_dx with its green turned over, arm with shade, roughness, metal.
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P tools/quay_paving.py -- <promenade/textures>"""
import bpy, numpy as np, os, sys
source = sys.argv[sys.argv.index("--") + 1]; out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art/surfaces/quay_paving"); os.makedirs(out, exist_ok=True)
def read(name):
    p = bpy.data.images.load(os.path.join(source, f"QuayPaving_{name}.jpg")); p.colorspace_settings.name = "Non-Color"
    a = np.empty(p.size[0] * p.size[1] * 4, np.float32); p.pixels.foreach_get(a); return a.reshape(p.size[1], p.size[0], 4)
def write(name, a, small=1):
    a = a[::small, ::small].copy(); p = bpy.data.images.new(name, a.shape[1], a.shape[0]); p.colorspace_settings.name = "Non-Color"; p.pixels.foreach_set(a.ravel())
    p.file_format = "JPEG"; p.filepath_raw = os.path.join(out, name + ".jpg"); p.save(quality=92)
write("diff", read("color"))
n = read("normal"); n[..., 1] = 1 - n[..., 1]; write("nor_dx", n)
r = read("roughness"); r[..., 1] = r[..., 0]; r[..., 0] = 1; r[..., 2] = 0; write("arm", r, 2)
print("QUAY PAVING OK")
