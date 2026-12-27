"""Are the statues good enough for the game?
nice blender -b --factory-startup --python-exit-code 1 -P statues/check.py -- <Statues.glb> [again=<the same, built a second time>]     stops with 1 if anything is wrong
Sizes and triangles as pieces.json says; closed skins, outward; under the limits; every place inside Baku, every piece with a place; two builds the same file."""
import sys, os, json, struct, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BAKU = (40.32, 40.45, 49.76, 49.96); MATERIALS = {'Bronze', 'Granite', 'Marble', 'Limestone', 'Water', 'Jet', 'Foam'}


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(blob, {5125: '<u4', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v.get('byteOffset', 0)).reshape(-1, w)
    out = {}
    for m in d['meshes']:
        P, N, F, k, M = [], [], [], 0, []
        for q in m['primitives']: p = get(q['attributes']['POSITION'])[:, [0, 2, 1]]*[1, -1, 1]; P.append(p); N.append(get(q['attributes']['NORMAL'])[:, [0, 2, 1]]*[1, -1, 1]); F.append(get(q['indices']).reshape(-1, 3).astype(np.int64) + k); k += len(p); M.append(d['materials'][q['material']]['name'])
        out[m['name']] = np.concatenate(P), np.concatenate(N), np.concatenate(F), M
    return d, out, len(b), hashlib.sha256(b).hexdigest()


def main():
    a = sys.argv[sys.argv.index('--') + 1:]; o = dict(x.split('=', 1) for x in a if '=' in x); d, made, size, sha = read([x for x in a if '=' not in x][0]); wrong = []; say = lambda ok, t: wrong.append(t) if not ok else None
    table = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; places = json.load(open(os.path.join(HERE, 'places.json'))); say(set(table) == set(made), f'pieces.json and the file differ: {sorted(set(table) ^ set(made))}'); say(size < 150e6, f'{size/1e6:.0f} MB'); say(not d.get('extensionsUsed'), 'extensions'); say(all(n.get('matrix') is None and n.get('translation') is None for n in d['nodes']), 'a mesh is not at the origin')
    for name, (P, N, F, M) in made.items():
        t = table.get(name)
        if not t: continue
        lo, hi = P.min(0), P.max(0); w = np.array([t['size'][k] for k in 'xyz']); say(np.abs(np.stack([lo, hi], 1) - w).max() < .002, f'{name}: size is not that of the table'); say(len(F) == t['triangles'] or abs(len(F) - t['triangles']) < 60, f"{name}: {len(F)} triangles, table {t['triangles']}"); say(len(F) <= t['limit'] <= 350000, f'{name}: too many triangles'); say(set(M) <= MATERIALS, f'{name}: {M}'); say(lo[2] <= -.39 or name == 'GirlOnBench', f'{name}: the foot ends at {lo[2]:.2f}')
        _, j = np.unique(np.round(P, 5), axis=0, return_inverse=True); G = j.ravel()[F]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]; n = j.max() + 1; E = np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]); k = E[:, 0]*n + E[:, 1]; b = E[:, 1]*n + E[:, 0]; u, c = np.unique(k, return_counts=True); u2, c2 = np.unique(b, return_counts=True); f = dict(zip(u2.tolist(), c2.tolist())); open_ = sum(max(x - f.get(q, 0), 0) for q, x in zip(u.tolist(), c.tolist())); say(open_ == 0, f'{name}: {open_} open edges')
        g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); vol = (P[F[:, 0]]*g).sum()/6; big = np.linalg.norm(g, axis=1) > 1e-7; turned = ((g*N[F].mean(1)).sum(1) < 0)[big].mean(); say(vol > 0, f'{name}: inside out'); say(turned < .01, f'{name}: {turned:.1%} of the normals look inward'); print(f'{name:18s} {len(F):7d} triangles, {open_} open edges, {vol:.1f} m3, {turned:.2%} normals inward')
    for q in places: say(q['piece'] in table, f"{q['piece']}: a place without a piece"); say(BAKU[0] < q['lat'] < BAKU[1] and BAKU[2] < q['lon'] < BAKU[3], f"{q['piece']}: not in Baku"); say(0 <= q['looks'] < 360 and q['sure'] in ('photo', 'likely') and q['photo'].startswith('http'), f"{q['piece']}: looks, sure or photo")
    say({q['piece'] for q in places} == set(table), 'a piece has no place')
    if 'again' in o: say(hashlib.sha256(open(o['again'], 'rb').read()).hexdigest() == sha, 'the second build is another file')
    print(f"{len(made)} pieces, {sum(len(x[2]) for x in made.values())} triangles, {size/1e6:.1f} MB, sha256 {sha[:16]}{', two builds alike' if 'again' in o else ''}"); [print('WRONG', x) for x in wrong]; print('good' if not wrong else f'{len(wrong)} things wrong'); sys.exit(1 if wrong else 0)


main()
