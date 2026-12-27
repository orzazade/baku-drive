"""All memorials in one file, one mesh each at the origin.
nice blender -b --factory-startup --python-exit-code 1 -P martyrs-lane/build.py -- out=<dir>/MartyrsLane.glb [only=Name,Name] [quick=1]
Writes pieces.json beside this file when everything is built (with only= or quick= only to table=<file>)."""
import sys, os, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import numpy as np
import laid, glb
MODULES = ('flame', 'lane', 'war', 'others')


def main():
    _, o = glb.options(sys.argv); out = o['out']; t0 = time.time(); only = set(o['only'].split(',')) if 'only' in o else None; made, table = [], []
    for m in MODULES:
        if not os.path.exists(os.path.join(HERE, m + '.py')): continue
        for maker in __import__(m).PIECES:
            if only and maker.__name__ not in only: continue
            p = maker(); S = p.done(); laid.clean(S); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); laid.shade(S, p.length if p.kind == 'run' else None, 'quick' in o); made.append((p.name, S)); box = p.hit
            if box == 'auto': box = ((lo[0] + hi[0])/2, (lo[1] + hi[1])/2, hi[2]/2), (hi[0] - lo[0], hi[1] - lo[1], hi[2])
            num = lambda a: [round(float(x), 3) + 0. for x in a]
            table.append(dict(name=p.name, what=p.what, kind=p.kind, **({'length': p.length} if p.length else {}), size=dict(x=num([lo[0], hi[0]]), y=num([lo[1], hi[1]]), z=num([lo[2], hi[2]])), height=round(float(hi[2]), 3), width=round(float(hi[0] - lo[0]), 3), depth=round(float(hi[1] - lo[1]), 3), triangles=n, limit=p.limit, materials=[m for m in laid.LOOK if m in S], hit=dict(middle=num(box[0]), size=num(box[1])) if box else None, **p.about))
            print(f"{p.name:22s} {n:7d} of {p.limit:7d} triangles  {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2]:.2f} m  {', '.join(S)}  {time.time() - t0:.0f} s", flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); b = laid.write(out, made); print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    t = o.get('table', None if only or 'quick' in o else os.path.join(HERE, 'pieces.json'))
    if t:
        with open(t, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(x, ensure_ascii=False) for x in table) + '\n]\n')


main()
