"""Shows that cars which stand in both files are the same in both: python3 (with numpy) or blender -b -P same.py -- old.glb new.glb
Points, normals, places on the sheet and triangles byte for byte, and every point of both maps up to the last row the old file uses."""
import json, struct, sys, zlib
import numpy as np


def read(path):
    b = open(path, 'rb').read()
    n = struct.unpack_from('<I', b, 12)[0]
    d = json.loads(b[20:20 + n])
    part = lambda i: b[28 + n + d['bufferViews'][i]['byteOffset']:][:d['bufferViews'][i]['byteLength']]
    maps = []
    for im in d['images']:
        p, i, raw = part(im['bufferView']), 8, b''
        while i < len(p):
            k, kind = struct.unpack_from('>I4s', p, i)
            if kind == b'IDAT': raw += p[i + 8:i + 8 + k]
            i += 12 + k
        maps.append(np.cumsum(np.frombuffer(zlib.decompress(raw), np.uint8).reshape(4096, -1)[:, 1:], 0, dtype=np.uint8))
    cars = {}
    for m in d['meshes']:
        cars[m['name']] = [(d['materials'][p['material']], *(part(d['accessors'][i]['bufferView']) for i in (*p['attributes'].values(), p['indices']))) for p in m['primitives']]
    return cars, maps


if __name__ == '__main__':
    old, new = (read(f) for f in [a for a in sys.argv if a.endswith('.glb')][-2:])
    other = [n for n in old[0] if old[0][n] != new[0].get(n)]
    ground = np.tile(old[1][0][-1, :old[1][0].shape[1] // 4096], 4096)
    last = np.nonzero((old[1][0] != ground).any(1))[0].max() + 1
    dots = sum(int((a[:last] != b[:last]).sum()) for a, b in zip(old[1], new[1]))
    print(len(old[0]), 'cars in the old file,', len(other), 'differ', other, '; new names', sorted(set(new[0]) - set(old[0])))
    print('maps: rows 0 to', last - 1, 'used by the old file,', dots, 'numbers differ')
    print('SAME' if not other and not dots else 'NOT THE SAME')
    sys.exit(bool(other or dots))
