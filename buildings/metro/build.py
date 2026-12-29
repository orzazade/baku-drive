"""All pieces of the metro in one file: the parts every station shares, and Nizami.
nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb [only=Name,Name] [keep=<folder>]
keep= stores the drawn pictures there and takes them from there while their code is the same: for trial builds.
Writes pieces.json beside this file when everything is built (with only= no table unless table=<file>)."""
import sys, os, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import numpy as np
import glb, core

GROUPS = ('track', 'tunnels', 'escalator', 'furniture', 'nizami', 'nizami_ends', 'nizami_top', 'mosaic')


def keep(folder):
    code = hashlib.sha256(b''.join(open(os.path.join(HERE, f + '.py'), 'rb').read() for f in ('core', 'scenes', 'mosaic', 'posters'))).hexdigest()[:12]; os.makedirs(folder, exist_ok=True)
    def kept(name, f):
        def get():
            p = os.path.join(folder, f'{name}-{code}.npz')
            if not os.path.exists(p): q = f(); np.savez(p, *[np.zeros(0) if a is None else a.astype('f4') for a in q])
            with np.load(p) as z: return tuple(None if z[k].size == 0 else z[k] for k in sorted(z.files, key=lambda n: int(n.split('_')[1])))
        return get
    for k, f in list(core.ART.items()): core.ART[k] = kept(k, f)


def main():
    _, o = glb.options(sys.argv); out = o['out']; t0 = time.time(); only = set(o['only'].split(',')) if 'only' in o else None; made, table = [], []
    for module in GROUPS:
        if not os.path.exists(os.path.join(HERE, module + '.py')): continue
        for name, maker in __import__(module).PIECES.items():
            if only and name not in only: continue
            p = maker(); assert p.name == name, name
            S = p.done(); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); made.append((p.name, S)); R = lambda a: [round(float(x), 3) + 0. for x in a]
            table.append(dict(name=p.name, group='nizami' if module.startswith(('nizami', 'mosaic')) else 'shared', what=p.what, size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), triangles=n, limit=p.limit, materials=[m for m in core.LOOK if m in S], **p.about_()))
            print(f"{p.name:20s} {n:6d} of {p.limit:6d} triangles  {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2] - lo[2]:.2f} m  {', '.join(S)}", flush=True)
    if 'keep' in o: keep(o['keep'])
    t1 = time.time(); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); b = core.write(out, made)
    print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s ({time.time() - t1:.0f} for the pictures), sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    t = o.get('table', None if only else os.path.join(HERE, 'pieces.json'))
    if not only: __import__('tunnels').write(HERE)
    if t:
        with open(t, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table) + '\n]\n')


main()
