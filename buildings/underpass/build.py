"""All pieces of the underpasses in one file.
nice blender -b --factory-startup --python-exit-code 1 -P underpass/build.py -- out=<dir>/Underpass.glb [only=Sand,HubLamp]
Writes pieces.json beside this file when everything is built."""
import sys, os, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import numpy as np
import parts, paint, pieces, things, glb
parts.shapes.TILE.update(paint.TILES)


def main():
    _, o = glb.options(sys.argv); out = o['out']; t0 = time.time(); only = o['only'].split(',') if 'only' in o else None; made, table = [], []; R = lambda a: [round(float(x), 3) + 0. for x in a]
    for maker in [*pieces.net_pieces(), *things.things()]:
        p = maker()
        if only and not any(p.name.startswith(k) for k in only): continue
        S = p.done(); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); made.append((p.name, S))
        table.append(dict(name=p.name, what=p.what, size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), triangles=n, materials=[m for m in paint.LOOK if m in S], hit=p.hit, ramps=p.ramps, lights=p.lights, **({'hole': p.hole} if p.hole else {})))
        print(f"{p.name:18s} {n:6d} triangles  x {lo[0]:.2f} {hi[0]:.2f}  y {lo[1]:.2f} {hi[1]:.2f}  z {lo[2]:.2f} {hi[2]:.2f}", flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); b = paint.write(out, made); print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    t = o.get('table', None if only else os.path.join(HERE, 'pieces.json'))
    if t:
        with open(t, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table) + '\n]\n')


main()
