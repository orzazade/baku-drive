"""All statues in one file, one mesh each, every mesh at the origin.
nice blender -b -t 8 --factory-startup --python-exit-code 1 -P statues/build.py -- out=<dir>/Statues.glb [only=Name,Name] [fine=.6] [quick=1]
Each statue is sculpted in a process of its own (jobs=3 at the same time). Writes pieces.json beside this file when everything is built at full fineness."""
import sys, os, json, time, hashlib, subprocess, tempfile, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import numpy as np

WHERE = {'Trial': ('poets', 'trial_heads'), 'NizamiStatue': ('poets', 'nizami'), 'FuzuliStatue': ('poets2', 'fuzuli'), 'NarimanovStatue': ('poets2', 'narimanov'), 'KorogluStatue': ('groups', 'koroglu'), 'SabirStatue': ('poets2', 'sabir'),
         'NatavanStatue': ('poets3', 'natavan'), 'LiberatedWoman': ('poets3', 'woman'), 'JabbarliStatue': ('poets3', 'jabbarli'), 'NasimiStatue': ('poets3', 'nasimi'), 'JavidGroup': ('groups', 'javid'), 'TaghiyevStatue': ('people', 'taghiyev'),
         'NiyaziStatue': ('suits', 'niyazi'), 'MagomayevStatue': ('suits', 'magomayev'), 'AkhundovStatue': ('suits', 'akhundov'), 'PushkinStatue': ('suits', 'pushkin'), 'HuseynzadeStatue': ('groups', 'huseynzade'), 'AlasgarStatue': ('people', 'alasgar'),
         'GirlOnBench': ('people', 'bench_girl'), 'GirlWithUmbrella': ('people', 'umbrella_girl')}
NAMES = [k for k in WHERE if k != 'Trial']


def make(name): m, f = WHERE[name]; return getattr(__import__(m), f)()


def one(name, o):
    """Sculpts, paints and shades one statue; what belongs in the table comes with it."""
    import posed, pack; posed.FINE = float(o.get('fine', 1)); p = make(name); S = p.done(quick='quick' in o); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); R = lambda a: [round(float(x), 3) + 0. for x in a]
    low = np.concatenate([s['V'][s['V'][:, 2] < min(2., .5*hi[2])] for s in S.values()]); a, b = low.min(0), low.max(0)      # a car meets the foot, not the outstretched arm
    return S, dict(name=name, what=p.what, kind='thing', size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), height=round(float(hi[2]), 3), width=round(float(hi[0] - lo[0]), 3), depth=round(float(hi[1] - lo[1]), 3), triangles=n, limit=p.limit, materials=[m for m in pack.LOOK if m in S], hit=dict(middle=R([(a[0] + b[0])/2, (a[1] + b[1])/2, hi[2]/2]), size=R([b[0] - a[0], b[1] - a[1], hi[2]])))


def main():
    import bpy, pack, glb
    _, o = glb.options(sys.argv); t0 = time.time()
    if 'part' in o:
        with open(o['part'], 'wb') as f: pickle.dump(one(o['only'], o), f, protocol=4)
        return
    names = o['only'].split(',') if 'only' in o else NAMES; tmp = tempfile.mkdtemp(); todo = list(names); run, bad = {}, []; extra = [f'{k}={o[k]}' for k in ('fine', 'quick') if k in o]
    while todo or run:
        while todo and len(run) < int(o.get('jobs', 3)): n = todo.pop(0); log = open(os.path.join(tmp, n + '.log'), 'w'); run[n] = subprocess.Popen([bpy.app.binary_path, '-b', '-t', '4', '--factory-startup', '--python-exit-code', '1', '-P', os.path.abspath(__file__), '--', 'only=' + n, 'part=' + os.path.join(tmp, n), *extra], stdout=log, stderr=subprocess.STDOUT)
        for n in list(run):
            if run[n].poll() is None: continue
            if run.pop(n).returncode: bad.append(n); print(open(os.path.join(tmp, n + '.log')).read()[-1500:])
            else: print(f'{n} {time.time() - t0:.0f} s', flush=True)
        time.sleep(.2)
    if bad: raise SystemExit('not built: ' + ', '.join(bad))
    made, table = [], []
    for n in names:
        with open(os.path.join(tmp, n), 'rb') as f: S, t = pickle.load(f)
        made.append((n, S)); table.append(t); print(f"{n:18s} {t['triangles']:7d} of {t['limit']:7d} triangles  {t['width']:.2f} x {t['depth']:.2f} x {t['height']:.2f} m  {', '.join(t['materials'])}"); os.remove(os.path.join(tmp, n)); os.remove(os.path.join(tmp, n + '.log'))
    os.rmdir(tmp); out = o['out']; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); b = pack.write(out, made); print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    t = o.get('table', None if 'only' in o or extra else os.path.join(HERE, 'pieces.json'))
    if t:
        with open(t, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table) + '\n]\n')


if __name__ == '__main__': main()
