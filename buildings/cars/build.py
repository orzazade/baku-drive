"""Builds all vehicles into Cars.glb.
blender -b --factory-startup --python-exit-code 1 -P build.py [-- out=/some/Cars.glb only=Name,Name jobs=4 free=1]
Four cars are worked out at a time, each in a Blender of its own; the file does not depend on that. free=1 prints the
measured sizes and does not compare them with cars.json."""
import sys, json, time, subprocess, tempfile, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import numpy as np
import bpy
import atlas, glb, models, police
from shapes import finish

args = dict(a.split('=', 1) for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if '=' in a)
spec = json.loads((ROOT / 'cars.json').read_text())['pieces']


def work(name, folder):
    """One car: its parts, and the pictures only it uses."""
    atlas.tiles.clear()
    car = models.make(name)
    names, raw = car.build().raw()
    car.knock(raw)
    own = [n for n in names if n not in atlas.BASIC]
    for i, n in enumerate(own): raw[f'c{i}'], raw[f'o{i}'] = atlas.paint(n)
    np.savez(folder / (name + '.npz'), names=np.array(names), own=np.array(own, dtype=str), colour=car.colour, **raw)


def main():
    start = time.time()
    only = args['only'].split(',') if 'only' in args else list(spec)
    folder = Path(tempfile.mkdtemp(prefix='cars-'))
    try:
        jobs = max(1, min(int(args.get('jobs', 4)), len(only)))
        runs = [subprocess.Popen([bpy.app.binary_path, '-b', '-t', '1', '--factory-startup', '--python-exit-code', '1', '-P', __file__, '--',
                                  'work=' + ','.join(only[i::jobs]), 'folder=' + str(folder)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(jobs)]
        for r in runs:
            text = r.communicate()[0]
            if r.returncode: print(text); raise SystemExit('a car could not be built')
        sizes, ready, data = {}, {}, {}
        for name in only:
            with np.load(folder / (name + '.npz')) as z: d = {k: z[k] for k in z.files}
            names = d['names'].tolist()
            for i, n in enumerate(d['own'].tolist()): ready[n] = d[f'c{i}'], d[f'o{i}']
            for n in names: sizes[n] = ready[n][0].shape[1::-1] if n in ready else atlas.BASIC[n][:2]
            data[name] = names, d
    finally:
        shutil.rmtree(folder)
    # The police cars came later: their tiles lie below all others, so nothing of the first 23 cars moves.
    first = {n for c in only if c not in police.MODELS for n in data[c][0]}
    places = atlas.layout(sizes, atlas.layout({n: sizes[n] for n in first}))
    cars = []
    for name in only:
        names, d = data[name]
        parts = finish(names, d, places)
        # The size in cars.json is that of the whole mesh: a last nudge of a few millimetres, wheels on the ground.
        P = np.vstack([p[0] for p in parts])
        lo, hi = P.min(0), P.max(0)
        want = np.array([spec[name][k] for k in ('width', 'length', 'height')])
        k = want / (hi - lo)
        if 'free' in args: k = want * 0 + 1; print('SIZE', name, *(hi - lo).round(2))
        assert abs(k - 1).max() < .008, (name, 'is', (hi - lo).round(3), 'and cars.json says', want)
        mid = (lo + hi) / 2 * [1, 1, 0] + lo * [0, 0, 1]
        cars.append((name, str(d['colour']), [(((p[0] - mid) * k).astype('<f4'), *p[1:]) for p in parts]))
        print(name, sum(len(p[3]) for p in parts), 'triangles', flush=True)
        for what, p in zip(('BeaconRed', 'BeaconBlue'), cars[-1][2][2:]): print('LENSES', name, what, json.dumps(police.middles(p[0], p[3])))
    for n in places:
        if n in atlas.BASIC: atlas.known(n)
    base, orm = atlas.sheets(places, ready)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool: images = list(pool.map(atlas.png, (base, orm)))
    out = Path(args.get('out', ROOT / 'Cars.glb'))
    glb.export(cars, images, out)
    print('WROTE', out, round(out.stat().st_size / 1e6, 1), 'MB, pictures', [round(len(i) / 1e6, 1) for i in images], 'MB,', round(time.time() - start), 's', flush=True)


if 'work' in args:
    for n in args['work'].split(','): work(n, Path(args['folder']))
else: main()
