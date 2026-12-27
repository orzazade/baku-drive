"""Do the flags of places.json hang on real poles, and has the still cloth gone from the buildings?
nice blender -b --factory-startup --python-exit-code 1 -P check_places.py -- <folder with the finished .glb files>          ends with 0 only when every flag was found and is right"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import check, struct


def piece(path, name):
    """Only the mesh `name` of a file with many."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); blob = b[28 + n:]; out = []
    for p in next(m for m in d['meshes'] if m['name'] == name)['primitives']: a = d['accessors'][p['attributes']['POSITION']]; v = d['bufferViews'][a['bufferView']]; out.append(np.frombuffer(blob, '<f4', a['count']*3, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3))
    q = np.concatenate(out).astype(float); return np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)


folder = sys.argv[sys.argv.index('--') + 1]; bad = 0; seen = {}
for p in json.load(open(os.path.join(here, 'places.json')))['flags']:
    f = os.path.join(folder, p['glb'] + '.glb'); key = (f, p.get('piece'))
    if not os.path.exists(f): print('BAD ', p['glb'], 'is not in', folder); bad += 1; continue
    if key not in seen: seen[key] = piece(f, p['piece']) if p.get('piece') else check.read(f)[0]
    P = seen[key]; foot, top, w, h = np.array(p['foot'], float), np.array(p['top'], float), p['width'], p['height']; r = np.hypot(*(P[:, :2] - foot[:2]).T); q = P[r < .26]; a = np.radians(p['turn']); s = (P[:, :2] - foot[:2])@np.array([np.cos(a), np.sin(a)])
    left = int(((P[:, 2] > top[2] - h) & (P[:, 2] < top[2] + .3) & (r < w) & (s > .3)).sum()); off = np.hypot(*(top - foot)[:2]); ok = len(q) and q[:, 2].min() < foot[2] + .3 and q[:, 2].max() > top[2] and off < .15 and not left; bad += not ok
    print('ok  ' if ok else 'BAD ', p.get('piece') or p['glb'], f'pole {q[:, 2].min():.2f} to {q[:, 2].max():.2f} m' if len(q) else 'no pole', f'- flag from {top[2]:.2f} m down, {off*100:.0f} cm beside the axis, {left} corners in the way of the cloth')
print('all good' if not bad else f'{bad} BAD'); sys.stdout.flush(); os._exit(1 if bad else 0)
