# Runs inside Blender: the lit signs of the train for every station, drawn in lamps as the train's own are (metro-train/signs.py in the repo of the buildings).
# blender -b --factory-startup --python-exit-code 1 --python tools/metro_signs.py -- <metro-train of the copy> <metro.json> <picture>
# One row for each station, the first at the top. Three columns: the next station, the station it stands at, where the train goes (on its nose).
import json, os, sys
import bpy
import numpy as np
home, plan, out = sys.argv[sys.argv.index("--") + 1:]
sys.path[:0] = [home]
import signs
from printed import Page
names = [s["name"] for s in json.load(open(plan))["stations"]]
WIDE, HIGH = (720, 720, 512), 104		# also in BakuMetroTrain.cpp
page = Page(sum(WIDE), HIGH * len(names), (.012, .015, .014))
big = lambda t: t.replace("i", "İ").replace("ı", "I").upper()
for k, name in enumerate(names):
    y = HIGH * (len(names) - 1 - k)
    signs.dots(page, "Növbəti: " + name, 0, y, WIDE[0], HIGH, (.15, 1., .30), (.012, .015, .014), 5)
    signs.dots(page, name, WIDE[0], y, WIDE[1], HIGH, (.15, 1., .30), (.012, .015, .014), 5)
    signs.dots(page, big(name), WIDE[0] + WIDE[1], y, WIDE[2], HIGH, (1., .62, .12), (.05, .055, .06), 5)
a = np.asarray(page.done(), dtype=np.float32)[..., :3]; h, w = a.shape[:2]
picture = bpy.data.images.new("signs", w, h); picture.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], 2).ravel())
picture.filepath_raw = out; picture.file_format = "PNG"; picture.save(); print("METRO SIGNS OK", w, h)
