"""Reads a .glb of many pieces: {name: [points, normals, triangles, paint of each triangle]}."""
import os, sys, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
import check as kit


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v['byteOffset']).reshape(-1, w)
    out = {}
    for node in doc['nodes']:
        assert not set(node) & {'translation', 'rotation', 'scale', 'matrix'}, node; L = [[] for _ in range(4)]; k = 0
        for p in doc['meshes'][node['mesh']]['primitives']:
            a = p['attributes']; v, m = (get(a[x]).astype(float) for x in ('POSITION', 'NORMAL')); f = get(p['indices']).reshape(-1, 3).astype(int)
            for q, x in zip(L, (np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), np.stack([m[:, 0], -m[:, 2], m[:, 1]], 1), f + k, np.full(len(f), p['material']))): q.append(x)
            k += len(v)
        out[node['name']] = [np.concatenate(x) for x in L]
    pictures = [(i['name'], *kit.measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc['images']]; return out, [m['name'] for m in doc['materials']], pictures, doc, len(b)
