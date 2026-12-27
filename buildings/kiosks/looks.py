"""Materials of the kiosks and the writer of the .glb: several meshes at the origin, pictures shared."""
import os, json, struct
import numpy as np
import pack, art
# material -> (picture, roughness, metal, own colour (linear) or None, light it gives (linear) or None)
LOOK = {'KioskMetal': ('metal', 1, 1, None, None), 'KioskWood': ('wood', 1, 1, None, None), 'KioskCloth': ('cloth', 1, 1, None, None), 'KioskStone': ('stone', 1, 1, None, None), 'KioskInside': ('metal', 1, 1, None, None), 'KioskGoods': ('goods', 1, 1, None, None), 'KioskGoodsInside': ('goods', 1, 1, None, None),
        'KioskSign': ('signs', 1, 1, None, None), 'KioskPoster': ('signs', 1, 1, None, None), 'KioskPrint': ('signs', 1, 1, None, None), 'KioskCanvas': ('canvas', 1, 1, None, None), 'KioskLamp': (None, .25, 0, (.86, .84, .78), (1., .82, .55)), 'Glass': (None, .05, 0, (.10, .13, .12, .10), None)}
BARE = ('Glass',)


def write(path, meshes, name, signs):
    """meshes: [(name, {material: arrays})]. name goes into the names of the pictures; signs: which kiosk's signs."""
    blob, views, acc, images, textures, mats = bytearray(), [], [], [], [], []; pics = {}
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    used = [m for m in LOOK if any(m in S for _, S in meshes)]; seen = {}
    def picture(k, i):
        if (k, i) not in seen:
            if k not in pics: pics[k] = art.draw(k, signs)
            images.append(dict(name=f"{name}_{k}_{('color', 'orm', 'normal')[i]}", mimeType='image/jpeg', bufferView=view(pack.jpg(pics[k][i], 88)))); textures.append(dict(source=len(images) - 1, sampler=0)); seen[k, i] = len(textures) - 1
        return dict(index=seen[k, i])
    for m in used:
        tex, rough, metal, colour, light = LOOK[m]; q = dict(roughnessFactor=rough, metallicFactor=metal); g = dict(name=m, pbrMetallicRoughness=q)
        if colour: q['baseColorFactor'] = [*colour, 1][:4]
        if m == 'Glass': g.update(alphaMode='BLEND', doubleSided=True)
        if tex:
            q['baseColorTexture'] = picture(tex, 0); q['metallicRoughnessTexture'] = picture(tex, 1); g['occlusionTexture'] = picture(tex, 1)
            if pics[tex][2] is not None: g['normalTexture'] = picture(tex, 2)
        if light: g['emissiveFactor'] = list(light)
        mats.append(g)
    nodes, M = [], []
    for n, S in meshes:
        prims = []
        for m in used:
            if m not in S: continue
            s = S[m]; V, N, F = s['V'], s['N'], s['F']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV = s['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]
            col = np.concatenate([np.round(np.clip(s['C']*s['ao'][:, None], 0, 1)*255), np.full((len(P), 1), 255)], 1).astype('u1')
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126), COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(F.astype('<u4').ravel(), 'SCALAR', 5125), material=used.index(m)))
        nodes.append(dict(name=n, mesh=len(M))); M.append(dict(name=n, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings kiosks'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=M, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    for k in ('images', 'textures'):
        if not doc[k]: del doc[k]
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(path)
