"""The things that stand on the walk along the sea in Baku, in one file, and the picture of its paving.
nice blender -b --factory-startup --python-exit-code 1 -P promenade/build.py -- out=<dir>/Promenade.glb [only=Name,Name] [paving=no]
Writes pieces.json and textures/ beside this file when everything is built (with only= nothing but the .glb and, with table=<file>, its table)."""
import sys, os, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'street-life'), os.path.join(HERE, '..', 'kit')]
import numpy as np
import shapes, pack, textures, glb, quay, paving
shapes.TILE.update(pack.TILES); shapes.PLAIN.update(StreetGoods=textures.spot('skin', 3))
pack.LOOK['LightBowl'] = (None, .07, 0, (.50, .52, .50), (1., .80, .52))       # clear glass, drawn closed: pale by day; the game sets its light to zero by day


def main():
    _, o = glb.options(sys.argv); out = o['out']; t0 = time.time(); only = set(o['only'].split(',')) if 'only' in o else None; made, table = [], []; R = lambda a: [round(float(x), 3) + 0. for x in a]
    for maker in quay.PIECES:
        p = maker()
        if only and p.name not in only: continue
        S = p.done(); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); pack.shade(S, length=p.length if p.kind == 'run' else None); made.append((p.name, S))
        mid, box = p.hit if p.hit != 'auto' else (np.array([*(lo + hi)[:2]/2, hi[2]/2]), np.array([*(hi - lo)[:2], hi[2]]))
        table.append(dict(name=p.name, group='promenade', what=p.what, kind=p.kind, **({'length': p.length} if p.length else {}), size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), height=round(float(hi[2]), 3), width=round(float(hi[0] - lo[0]), 3), depth=round(float(hi[1] - lo[1]), 3), triangles=n, limit=p.limit, materials=[m for m in pack.LOOK if m in S], hit=dict(middle=R(mid), size=R(box)), **p.about))
        print(f"{p.name:12s} {n:5d} of {p.limit:5d} triangles  {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2]:.2f} m  {', '.join(S)}")
    need = {pack.LOOK[m][0] for _, S in made for m in S} - {None}; art = {k: f() for k, f in textures.ALL.items() if k in need}; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    b = pack.write(out, made, art); print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    if not only and o.get('paving') != 'no': paving.save(os.path.join(HERE, 'textures')); print(f'paving: {paving.N} px = {paving.SIZE} m, {time.time() - t0:.0f} s')
    t = o.get('table', None if only else os.path.join(HERE, 'pieces.json'))
    if t:
        with open(t, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table) + '\n]\n')


main()
