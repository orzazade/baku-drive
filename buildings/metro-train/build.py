"""All pieces of the metro train in one file.
nice blender -b --factory-startup --python-exit-code 1 -P metro-train/build.py -- out=<dir>/MetroTrain.glb [only=HeadCar,Bogie] [bare=1]
Writes pieces.json and places.json beside this file when everything is built. bare=1 leaves the inside out, for a quick look at the outside."""
import sys, os, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'street-life'), os.path.join(HERE, '..', 'kit')]
import numpy as np
import shapes, look, glb
shapes.TILE.update(look.TILES)
import shell, under, doors, places
try: import saloon
except ImportError: saloon = None
from sizes import *


def car(p, head, bare):
    shell.shell(p, head); under.floor_gear(p, head)
    if not bare: saloon.saloon(p, head)


PIECES = [('HeadCar', 'the car with the cab: outside, inside, everything under the floor but the bogies', 400000, lambda p, b: car(p, True, b)), ('MiddleCar', 'the car without a cab, open at both ends', 400000, lambda p, b: car(p, False, b)),
          ('Bogie', 'frame, springs, motors, shoes; without wheels', 30000, lambda p, b: under.bogie(p)), ('Wheels', 'one wheel set; turns about y', 12000, lambda p, b: under.wheels(p)),
          ('DoorLeft', 'the leaf on the left for somebody on the platform', 6000, lambda p, b: doors.left(p)), ('DoorRight', 'the leaf on the right for somebody on the platform', 6000, lambda p, b: doors.right(p))]


def main():
    _, o = glb.options(sys.argv); out = o['out']; t0 = time.time(); only = set(o['only'].split(',')) if 'only' in o else None; made, table = [], []
    for name, what, limit, maker in PIECES:
        if only and name not in only: continue
        p = shapes.Piece(name, what, limit=limit, seed=1); maker(p, 'bare' in o); S = look.shade(p.done()); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); made.append((name, S)); R = lambda a: [round(float(x), 3) + 0. for x in a]
        table.append(dict(name=name, what=what, size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), triangles=n, limit=limit, materials=[m for m in look.LOOK if m in S], **places.about(name)))
        print(f"{name:10s} {n:7d} of {limit:6d} triangles  x {lo[0]:.2f} {hi[0]:.2f}  y {lo[1]:.2f} {hi[1]:.2f}  z {lo[2]:.2f} {hi[2]:.2f}  {time.time() - t0:.0f} s  " + ', '.join(f"{k} {len(s['F'])}" for k, s in S.items()), flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); b = look.write(out, made); print(f'{len(made)} pieces, {sum(t["triangles"] for t in table)} triangles, {b/1e6:.1f} MB, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    if not only and 'bare' not in o:
        with open(os.path.join(HERE, 'pieces.json'), 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table) + '\n]\n')
        with open(os.path.join(HERE, 'places.json'), 'w') as f: json.dump(places.places(), f, ensure_ascii=False, indent=1)


main()
