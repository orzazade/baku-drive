"""All small pieces of the street in one file.
nice blender -b --factory-startup --python-exit-code 1 -P street-life/build.py -- out=<dir>/StreetLife.glb [only=Name,Name] [group=1]
Writes pieces.json beside this file when everything is built (with only= or group= only to table=<file>)."""
import sys, os, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import numpy as np
import shapes, pack, textures, glb
shapes.TILE.update(pack.TILES); shapes.PLAIN.update(StreetGoods=textures.spot('skin', 3), StreetSigns=textures.spot('plain', 8), StreetScreen=textures.spot('dark'))

GROUPS = {1: 'lights', 2: 'edges', 3: 'trade', 4: 'yards', 5: 'bigroad'}


def main():
    _, o = glb.options(sys.argv); out = o['out']; t0 = time.time(); only = set(o['only'].split(',')) if 'only' in o else None; made, table = [], []
    for g, module in GROUPS.items():
        if 'group' in o and str(g) not in o['group'].split(','): continue
        if not os.path.exists(os.path.join(HERE, module + '.py')): continue
        for maker in __import__(module).PIECES:
            p = maker()
            if only and p.name not in only: continue
            S = p.done(); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); pack.shade(S, length=p.length if p.kind == 'run' else None); made.append((p.name, S))
            up = max(lo[2], 0); mid, box = ((lo + hi)/2, hi - lo) if p.hit == 'auto' else (p.hit if p.hit else (None, None))
            if p.hit == 'auto': mid = np.array([mid[0], mid[1], (up + hi[2])/2]); box = np.array([box[0], box[1], hi[2] - up])
            R = lambda a: [round(float(x), 3) + 0. for x in a]
            table.append(dict(name=p.name, group=g, what=p.what, kind=p.kind, **({'length': p.length} if p.length else {}), size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), height=round(float(hi[2]), 3), width=round(float(hi[0] - lo[0]), 3), depth=round(float(hi[1] - lo[1]), 3), triangles=n, limit=p.limit, materials=[m for m in pack.LOOK if m in S], hit=None if mid is None else dict(middle=R(mid), size=R(box)), **p.about))
            print(f"{p.name:18s} {n:5d} of {p.limit:5d} triangles  {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2]:.2f} m  {', '.join(S)}")
    need = {pack.LOOK[m][0] for _, S in made for m in S} - {None}; art = {k: f() for k, f in textures.ALL.items() if k in need}; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    b = pack.write(out, made, art); print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    t = o.get('table', None if only or 'group' in o else os.path.join(HERE, 'pieces.json'))
    if t:
        with open(t, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table) + '\n]\n')


main()
