"""The paints, their pictures (all drawn here) and the writer: all pieces in one .glb, one mesh each at the origin."""
import os, sys, json, struct, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
import pictures
from pictures import band

# paint -> (picture, roughness, metal, own colour (linear), extra)
LOOK = {'Stone': ('stone', .5, 0, (1., 1., 1.)), 'Marble': ('stone', .13, 0, (1., 1., 1.)), 'Terrazzo': ('terrazzo', .16, 0, (1., 1., 1.)), 'Granite': ('granite', .45, 0, (1., 1., 1.)), 'White': ('plaster', .7, 0, (1., 1., 1.)), 'Steel': (None, .28, .9, (.8, .8, .8)), 'Lamp': (None, .5, 0, (1., 1., 1.)), 'GlowSign': (None, .4, 0, (1., 1., 1.)),
        'Glass': (None, .04, 0, (.75, .82, .80)), 'GreenGlass': (None, .05, 0, (.10, .36, .22)), 'Print': ('print', .35, 0, (1., 1., 1.))}
TILES = {'Stone': 2.4, 'Marble': 2.4, 'Terrazzo': 1., 'Granite': 1.3, 'White': 2.5, 'Steel': 1., 'Lamp': 1., 'Glass': 1., 'GreenGlass': 1., 'Print': 1.}
SEE = .22                      # how much of the pane itself one sees


def stone():
    """Sawn sandstone: clouds and thin wandering veins along the bed, a few pits. Nearly grey, the corners carry the colour."""
    n = 1024; c = band(n, 1, 8, 3, 2.2, 1.); f = band(n, 40, 200, 4); w = band(n, 2, 18, 5, 2.4, .8); vein = np.exp(-(w/.10)**2)*np.clip(band(n, 1, 5, 6), 0, 2); pit = np.clip(band(n, 60, 260, 7) - 2.9, 0, 1)
    a = np.clip(.89 + .026*c + .014*f - .055*vein - .25*pit, 0, 1); return np.stack([a, a**1.05, a**1.12], 2), pictures.orm(np.ones((n, n)), np.clip(.92 + .1*c*.5 + .05*f, .4, 1))


def chips(n, seed, sizes, share):
    """Chips of stone: which of the scattered seeds is the nearest one, on a tile that repeats. Returns distance to the edge of the chip and its number."""
    r = np.random.default_rng(seed); k = sizes; P = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), 2).reshape(-1, 2) + r.random((k*k, 2)))/k; y, x = np.mgrid[:n, :n]/n; ci, cj = (x*k).astype(int), (y*k).astype(int); best = np.full((n, n), 9.); second = best.copy(); who = np.zeros((n, n), int)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = (ci + di) % k, (cj + dj) % k; q = P[j*k + i]; dx = abs(x - q[..., 0]); dy = abs(y - q[..., 1]); d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)); m = d < best; second = np.where(m, best, np.minimum(second, d)); who = np.where(m, j*k + i, who); best = np.minimum(best, d)
    return (second - best)*k, who, r.random((k*k, 3))


def terrazzo():
    """Ground and polished: chips of three sizes in cement. One picture covers four tiles of 50 cm with thin dark joints."""
    n = 1024; a = np.full((n, n, 3), .80); e, w, r = chips(n, 11, 128, .7); v = r[w]; m = np.clip((e - .10)*6, 0, 1)*(v[..., 1] < .82); tone = np.where(v[..., 0] < .20, .40, np.where(v[..., 0] < .34, .66, .84 + .16*v[..., 2])); a = a*(1 - m[..., None]) + (tone*m)[..., None]
    e, w, r = chips(n, 12, 190, .5); v = r[w]; m = np.clip((e - .2)*4, 0, 1)*(v[..., 1] < .4)*.7; a = a*(1 - m[..., None]) + ((.35 + .6*v[..., 0])*m)[..., None]
    y, x = np.mgrid[:n, :n]/n*2; j = np.minimum(np.minimum(x % 1, 1 - x % 1), np.minimum(y % 1, 1 - y % 1)); s = band(n, 1, 6, 13); a = a*(1 - .03*s[..., None]); a[j < .0045] = .34; rough = .85 + .22*np.clip(s, -1, 2)*.6; rough[j < .0045] = 3.
    return np.clip(a*np.array([1., .985, .95]), 0, 1), pictures.orm(np.ones((n, n)), np.clip(rough/1.6, .2, 1))


def granite():
    n = 512; g = .84 + .075*band(n, 50, 190, 21) + .03*band(n, 1, 8, 22); g = np.where(band(n, 60, 200, 23) > 1.7, g*.6, g); g = np.clip(g, 0, 1); return np.stack([g, g*.99, g*.97], 2), pictures.orm(np.ones((n, n)), np.clip(.8 + .15*band(n, 1, 9, 24), .4, 1))


def plaster():
    """Paint on concrete, many coats: hardly any grain, grey breath and a few old runs of water."""
    n = 512; a = .97 - .009*band(n, 1, 6, 31) - .006*band(n, 40, 200, 32) - .02*np.clip(band(n, 3, 40, 33, 1., 7.) - 1.6, 0, 2); a = np.clip(a, 0, 1); return np.stack([a, a**1.05, a**1.14], 2), pictures.orm(np.ones((n, n)), np.ones((n, n)))


def print_():
    import prints; return prints.sheet(), None


ART = dict(stone=stone, terrazzo=terrazzo, granite=granite, plaster=plaster, print=print_)


def jpg(a, q=90):
    d = tempfile.mkdtemp(); pictures.save(d, 'p', a, q); p = os.path.join(d, 'p.jpg'); b = open(p, 'rb').read(); os.remove(p); os.rmdir(d); return b


def write(path, pieces):
    """pieces: [(name, {paint: arrays})]."""
    blob, views, acc, images, textures, mats, seen, art = bytearray(), [], [], [], [], [], {}, {}
    def view(b, target=None): blob.extend(bytes(-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    def picture(name, i):
        if (name, i) not in seen: images.append(dict(name=f"Underpass_{name}_{('color', 'orm')[i]}", mimeType='image/jpeg', bufferView=view(jpg(art[name][i])))); textures.append(dict(source=len(images) - 1, sampler=0)); seen[name, i] = len(textures) - 1
        return dict(index=seen[name, i])
    used = [m for m in LOOK if any(m in S for _, S in pieces)]
    for m in used:
        tex, rough, metal, colour = LOOK[m]; q = dict(roughnessFactor=rough, metallicFactor=metal, baseColorFactor=[*colour, {'Glass': SEE, 'GreenGlass': .5}.get(m, 1)]); mats.append(dict(name=m, pbrMetallicRoughness=q, **(dict(alphaMode='BLEND') if 'Glass' in m else {}), **(dict(emissiveFactor=[1., .96, .88]) if m == 'Lamp' else dict(emissiveFactor=[1., 1., 1.]) if m == 'GlowSign' else {})))
        if tex:
            if tex not in art: art[tex] = ART[tex]()
            q['baseColorTexture'] = picture(tex, 0)
            if art[tex][1] is not None: q['metallicRoughnessTexture'] = picture(tex, 1)
    nodes, meshes = [], []
    for name, S in pieces:
        prims = []
        for m in used:
            if m not in S: continue
            s = S[m]; V, N, F = s['V'], s['N'], s['F']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV = s['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]; big = len(P) > 65535
            col = np.concatenate([np.round(np.clip(s['C'], 0, 1)*255), np.full((len(P), 1), 255)], 1).astype('u1')
            prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126), COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(F.astype('<u4' if big else '<u2').ravel(), 'SCALAR', 5125 if big else 5123), material=used.index(m)))
        nodes.append(dict(name=name, mesh=len(meshes))); meshes.append(dict(name=name, primitives=prims))
    blob.extend(bytes(-len(blob) % 4)); doc = dict(asset=dict(version='2.0', generator='baku-buildings underpass'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(path)
