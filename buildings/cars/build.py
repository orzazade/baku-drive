"""Build a complete fleet in one Blender process. See README for group names and measurements."""
import sys, json, time, tempfile, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import numpy as np
import atlas, glb, models, police
from shapes import finish

args = dict(a.split('=', 1) for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if '=' in a)
group = args.get('group', 'cars')
filename = {'cars': 'Cars.glb', 'sports': 'SportsCars.glb', 'soviet': 'SovietCars.glb'}[group]
spec = json.loads((ROOT / (group + '.json')).read_text())['pieces']


def work(name, folder):
    """One car: its parts, and the pictures only it uses."""
    atlas.tiles.clear()
    car = models.make(name)
    names, raw = car.build().raw()
    car.knock(raw)
    raw['wheels'] = np.array(car.bag.wheels)
    raw['plate'] = next(n.split()[1] for n in names if n.startswith('plate '))
    own = [n for n in names if n not in atlas.BASIC]
    for i, n in enumerate(own): raw[f'c{i}'], raw[f'o{i}'] = atlas.paint(n)
    np.savez(folder / (name + '.npz'), names=np.array(names), own=np.array(own, dtype=str), colour=car.colour, **raw)


def main():
    start = time.time()
    only = args['only'].split(',') if 'only' in args else list(spec)
    folder = Path(tempfile.mkdtemp(prefix='cars-'))
    try:
        for name in only:
            print('Building', name, flush=True)
            work(name, folder)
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
        if 'free' in args:
            want = np.round((hi - lo).astype(float), 2)
            k = want / (hi - lo)
            print('SIZE', name, *(hi - lo).round(2))
        assert abs(k - 1).max() < .008, (name, 'is', (hi - lo).round(3), 'and cars.json says', want)
        mid = (lo + hi) / 2 * [1, 1, 0] + lo * [0, 0, 1]
        wheels = []
        for x, y, radius, width, rim in d['wheels']:
            for side in (1, -1):
                centre = (np.array([side * (x - width / 2), y, radius]) - mid) * k
                wheels.append(dict(centre=centre.round(4).tolist(), radius=round(float(radius * k[2]), 4),
                                   width=round(float(width * k[0]), 4), rimRadius=round(float(rim * k[2]), 4)))
        measured = dict(width=want[0], length=want[1], height=want[2], wheels=wheels, plate=str(d['plate']))
        if 'free' in args:
            print('MEASURE', name, json.dumps(measured))
        elif 'wheels' in spec[name]:
            assert all(spec[name][key] == v for key, v in measured.items()), (name, measured)
        cars.append((name, str(d['colour']), [(((p[0] - mid) * k).astype('<f4'), *p[1:]) for p in parts]))
        print(name, sum(len(p[3]) for p in parts), 'triangles', flush=True)
        for what, p in zip(('BeaconRed', 'BeaconBlue'), cars[-1][2][2:]): print('LENSES', name, what, json.dumps(police.middles(p[0], p[3])))
    for n in places:
        if n in atlas.BASIC: atlas.known(n)
    base, orm = atlas.sheets(places, ready)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool: images = list(pool.map(atlas.png, (base, orm)))
    out = Path(args.get('out', ROOT / filename))
    glb.export(cars, images, out)
    print('WROTE', out, round(out.stat().st_size / 1e6, 1), 'MB, pictures', [round(len(i) / 1e6, 1) for i in images], 'MB,', round(time.time() - start), 's', flush=True)


main()
