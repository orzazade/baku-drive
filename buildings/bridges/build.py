"""Makes every piece of the bridges in one go: <dir>/Bridges.glb, and pieces.json beside this file and beside the .glb.

blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/Bridges.glb
"""
import sys, os, json, time
from pathlib import Path
root = Path(__file__).resolve().parent; sys.path.insert(0, str(root)); sys.dont_write_bytecode = True
import numpy as np
import parts, pieces, textures

args = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:])
out = Path(args.get('out', 'Bridges.glb')).resolve(); out.parent.mkdir(parents=True, exist_ok=True); t0 = time.time()
P = pieces.build(); table = {}
for p in P:
    m = p.mesh(); V = np.concatenate([x[0] for x in m.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(x[4]) for x in m.values())
    d = dict(what=p.what); d.update(repeats=round(p.length, 3) if p.length else None, size=[round(float(x), 3) for x in hi - lo], low=[round(float(x), 3) for x in lo], high=[round(float(x), 3) for x in hi], triangles=n, most=p.limit, materials=['Bridge' + k for k in m], hit=p.hit)
    if p.stretch: d['stretch'] = list(p.stretch)
    if p.ground: d['ground'] = True
    table[p.name] = d; print(f"{p.name:20s} {n:5d} triangles  {hi[0] - lo[0]:6.2f} x {hi[1] - lo[1]:5.2f} x {hi[2] - lo[2]:5.2f} m  {', '.join(m)}")
text = '{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in table.items()) + '\n}\n'
for f in (root/'pieces.json', out.with_name('pieces.json')): f.write_text(text)
pics = textures.write(str(out.parent/'pictures')); parts.write(str(out), P, pics)
print(len(P), 'pieces', sum(d['triangles'] for d in table.values()), 'triangles', round(out.stat().st_size/1e6, 2), 'MB', round(time.time() - t0, 1), 's')
