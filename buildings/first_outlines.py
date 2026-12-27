"""Outlines of the first models, the ones that stand in the game now: what a new building has to fit. Runs on the computer, where those models are:
blender -b --factory-startup --python-exit-code 1 -P first_outlines.py -- <folder of the game> <name> ...   (writes first-outlines.json, keeps the names it had)
For each: box in metres, turn and place in the city, and the outer line at some heights, x to the right of the front, y to the back, z up from the street."""
import bpy, json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); game, *names = sys.argv[sys.argv.index("--") + 1:]
city = {k["model"]: k for k in json.load(open(f"{game}/target/city/city.json"))["landmarks"]}
file = f"{here}/first-outlines.json"; out = json.load(open(file)) if os.path.exists(file) else {}
CELL = .2

def slice_lines(tri, z):
    """Outer lines of everything between z - .5 and z + .5, seen from above."""
    lo, hi = tri[:, :, 2].min(1), tri[:, :, 2].max(1); t = tri[(lo < z + .5) & (hi > z - .5)]
    if not len(t): return []
    # Points spread over each triangle, those in the slice are marked on a grid.
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    size = np.sqrt(np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2); long = np.maximum(np.linalg.norm(b - a, axis=1), np.maximum(np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1)))
    pts = []
    for n in (2, 4, 8, 16, 32, 64, 128, 256, 512):
        pick = (long / (CELL * .7) <= n) & (long / (CELL * .7) > n / 2) if n > 2 else long / (CELL * .7) <= 2
        if not pick.any(): continue
        u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); keep = u + v <= 1.0001; u, v = u[keep], v[keep]
        A, B, C = a[pick], b[pick], c[pick]
        for i in range(0, len(A), 2000):
            p = A[i:i+2000, None] + (B[i:i+2000] - A[i:i+2000])[:, None] * u[None, :, None] + (C[i:i+2000] - A[i:i+2000])[:, None] * v[None, :, None]
            p = p.reshape(-1, 3); pts.append(p[abs(p[:, 2] - z) <= .5][:, :2])
    p = np.concatenate(pts)
    if not len(p): return []
    low = p.min(0) - 4 * CELL; g = np.zeros(np.ceil((p.max(0) - low) / CELL).astype(int) + 5, bool); q = ((p - low) / CELL).astype(int); g[q[:, 0], q[:, 1]] = True
    # Small gaps closed, then everything the outside can reach is outside.
    fat = g.copy()
    for ax in (0, 1):
        for d in (-1, 1): fat |= np.roll(g, d, ax)
    outside = np.zeros_like(fat); outside[0, :] = outside[-1, :] = outside[:, 0] = outside[:, -1] = True
    while True:
        more = outside.copy()
        for ax in (0, 1):
            for d in (-1, 1): more |= np.roll(more, d, ax)
        more &= ~fat
        if (more == outside).all(): break
        outside = more
    solid = ~outside; lines, seen = [], np.zeros_like(solid)
    for sx, sy in np.argwhere(solid & ~np.roll(solid, 1, 0)):
        if seen[sx, sy]: continue
        # Walk along the edge with the building on the right hand.
        at, d, line = (sx, sy), 0, []; around = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        start = None
        for _ in range(200000):
            seen[at] = True; line.append(at)
            for turn in (-1, 0, 1, 2):
                e = (d + turn) % 4; n = (at[0] + around[e][0], at[1] + around[e][1])
                if solid[n]: at, d = n, e; break
            else: break
            if start is None: start = (at, d)
            elif (at, d) == start: break
        pts2 = np.array(line, float) * CELL + low + CELL / 2
        if len(pts2) < 12: continue
        lines.append(simple(pts2, .3).round(2).tolist())
    return [l for l in lines if len(l) > 2]

def simple(p, off):
    """The same line with as few points as possible, nowhere further away than `off`."""
    keep = np.zeros(len(p), bool); far = int(np.argmax(np.linalg.norm(p - p[0], axis=1))); keep[[0, far, len(p) - 1]] = True; todo = [(0, far), (far, len(p) - 1)]
    while todo:
        i, j = todo.pop()
        if j <= i + 1: continue
        d = p[j] - p[i]; n = np.linalg.norm(d); m = p[i+1:j] - p[i]
        away = abs(m[:, 0] * d[1] - m[:, 1] * d[0]) / n if n > 1e-6 else np.linalg.norm(m, axis=1)
        k = int(np.argmax(away))
        if away[k] > off: keep[i + 1 + k] = True; todo += [(i, i + 1 + k), (i + 1 + k, j)]
    return p[keep]

for name in names:
    k = city[name]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=k["file"])
    tri = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not (o.name == name or len(bpy.context.scene.objects) == 1): continue
        o.data.calc_loop_triangles(); v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        i = np.empty(len(o.data.loop_triangles) * 3, int); o.data.loop_triangles.foreach_get("vertices", i)
        w = np.array(o.matrix_world); v = v @ w[:3, :3].T + w[:3, 3]; tri.append(v[i].reshape(-1, 3, 3))
    tri = np.concatenate(tri); low, high = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    heights = [1.0] + [round(float(high[2] * f), 1) for f in (.15, .3, .5, .7, .85, .95)]
    out[name] = {"box": [low.round(2).tolist(), high.round(2).tolist()], "triangles": len(tri), "at": [round(v, 1) for v in k["at"]], "turn": round(k["turn"], 1),
        "lines": {str(z): slice_lines(tri, z) for z in heights}}
    print("OUTLINE", name, len(tri), low.round(1), high.round(1), {z: [len(l) for l in q] for z, q in out[name]["lines"].items()})
json.dump(out, open(file, "w"), separators=(",", ":"))
