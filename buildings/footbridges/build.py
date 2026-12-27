"""All pieces of the footbridges in one file.
nice blender -b --factory-startup --python-exit-code 1 -P footbridges/build.py -- out=<dir>/Footbridges.glb [only=Name,Name] [kind=Dome]
Writes pieces.json beside this file when everything is built."""
import sys, os, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import numpy as np
import parts, packing as pack, glb
parts.shapes.TILE.update(pack.TILES)

KINDS = {'Dome': 'dome', 'Flat': 'flat_', 'Open': 'open_', 'Banner': 'banners'}


def main():
    _, o = glb.options(sys.argv); out = o['out']; t0 = time.time(); only = set(o['only'].split(',')) if 'only' in o else None; made, table = [], []
    for kind, module in KINDS.items():
        if 'kind' in o and kind not in o['kind'].split(','): continue
        if not os.path.exists(os.path.join(HERE, module + '.py')): continue
        for maker in __import__(module).PIECES:
            p = maker()
            if only and p.name not in only: continue
            S = p.done(); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); pack.shade(S); made.append((p.name, S)); R = lambda a: [round(float(x), 3) + 0. for x in a]
            table.append(dict(name=p.name, kind=kind, what=p.what, size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), triangles=n, limit=p.limit, materials=[m for m in pack.LOOK if m in S], hit=[dict(middle=R(h['middle']), size=R(h['size'])) for h in (p.hit if isinstance(p.hit, list) else [])]))
            print(f"{p.name:16s} {n:6d} of {p.limit:6d} triangles  x {lo[0]:.2f} {hi[0]:.2f}  y {lo[1]:.2f} {hi[1]:.2f}  z {lo[2]:.2f} {hi[2]:.2f}  {', '.join(S)}", flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); b = pack.write(out, made); print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    t = o.get('table', None if only or 'kind' in o else os.path.join(HERE, 'pieces.json'))
    if t:
        with open(t, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table) + '\n]\n')


main()
