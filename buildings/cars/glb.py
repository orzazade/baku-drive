"""Writes all vehicles into one binary glTF with one pair of maps."""
import json, struct
import numpy as np

PAINTS = [('Fittings', (255,) * 3), ('TintPaint', (255,) * 3), ('CabPurple', (94, 46, 123)), ('TransitRed', (194, 26, 36)),
          ('BeaconRed', (255,) * 3), ('BeaconBlue', (255,) * 3)]


def export(cars, images, path):
    """cars: (name, paint material, [paint arrays, fitting arrays, and on police cars red and blue lenses]) with arrays (positions, normals, places, triangles)."""
    blob = bytearray()
    doc = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(cars))))], nodes=[], meshes=[],
               bufferViews=[], accessors=[], images=[], textures=[], materials=[])

    def view(data):
        blob.extend(bytes(-len(blob) % 4))
        doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(data)))
        blob.extend(data)
        return len(doc['bufferViews']) - 1

    def save(a, index=False):
        small = index and np.max(a) < 65535
        a = np.asarray(a, ('<u2' if small else '<u4') if index else '<f4')
        if index: a = a.ravel()
        e = dict(bufferView=view(a.tobytes()), componentType=(5123 if small else 5125) if index else 5126, count=len(a),
                 type='SCALAR' if index else 'VEC%d' % a.shape[1])
        if not index: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        doc['accessors'].append(e)
        return len(doc['accessors']) - 1

    for name, data in zip(('Coachwork', 'Finishes'), images):
        doc['images'].append(dict(name=name, bufferView=view(data), mimeType='image/png'))
        doc['textures'].append(dict(source=len(doc['images']) - 1))
    for name, rgb in PAINTS:
        f = [((c / 255 + .055) / 1.055) ** 2.4 for c in rgb] + [1]
        doc['materials'].append(dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=f, baseColorTexture=dict(index=0),
                                     metallicRoughnessTexture=dict(index=1)), occlusionTexture=dict(index=1)))
    doc['materials'][0].update(alphaMode='BLEND', doubleSided=True)
    # Optional clear coat. Importers that only read core glTF still get the base metal and roughness.
    doc['extensionsUsed'] = ['KHR_materials_clearcoat']
    for material in doc['materials'][1:4]:
        material['extensions'] = {'KHR_materials_clearcoat': dict(clearcoatFactor=1., clearcoatRoughnessFactor=.03)}
    flip = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], -1)
    for i, (name, paint, parts) in enumerate(cars):
        doc['nodes'].append(dict(name=name, mesh=i))
        prims = []
        for (P, N, t, F), m in zip(parts, (paint, 'Fittings', 'BeaconRed', 'BeaconBlue')):
            at = dict(POSITION=save(flip(P)), NORMAL=save(flip(N)), TEXCOORD_0=save(t))
            prims.append(dict(attributes=at, material=[p[0] for p in PAINTS].index(m), indices=save(F, True)))
        doc['meshes'].append(dict(name=name, primitives=prims))
    doc['buffers'] = [dict(byteLength=len(blob))]
    js = json.dumps(doc, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    blob += bytes(-len(blob) % 4)
    path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(blob), len(js), b'JSON') + js
                     + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
