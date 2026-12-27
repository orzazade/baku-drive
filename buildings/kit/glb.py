"""From laid stones to the file the game reads: shade in the corners, weather, the .glb itself. Used by every build.py."""
import bpy, os, json, struct
import numpy as np
import mason


def options(argv):
    """What stands behind -- on the command line: (plain words, name=value)."""
    a = argv[argv.index('--') + 1:] if '--' in argv else []
    return [x for x in a if '=' not in x], dict(x.split('=', 1) for x in a if '=' in x)


def shade(S, gpu=None, quick=False, reach=2.2, samples=24):
    """Light that reaches each corner from the open sky, from Cycles. Dirt stays where little gets in.
    gpu ('OPTIX', 'METAL') is only for trial builds: the final file is made on the processor, which gives the same on every machine."""
    if quick: return {k: np.ones(len(s['V'])) for k, s in S.items()}
    names = list(S); V = np.concatenate([S[k]['V'] + S[k]['N']*0 for k in names]); n = np.cumsum([0] + [len(S[k]['V']) for k in names]); F = np.concatenate([S[k]['F'] + n[i] for i, k in enumerate(names)])
    me = bpy.data.meshes.new('all'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start', np.arange(0, len(F)*3, 3, dtype=np.int32)); me.update(); a = me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a
    ob = bpy.data.objects.new('all', me); sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o != ob]; sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if gpu:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = gpu; p.get_devices()
        for d in p.devices: d.use = d.type == gpu
    mat = bpy.data.materials.new('m'); me.materials.append(mat); sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU' if gpu else 'CPU'; sc.cycles.samples = samples; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance = reach
    sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    q = np.empty(len(V)*4, np.float32); me.color_attributes['ao'].data.foreach_get('color', q); q = q.reshape(-1, 4)[:, 0]; bpy.data.objects.remove(ob); return {k: q[n[i]:n[i + 1]] for i, k in enumerate(names)}


def noise3(P, step, salt):
    """Smooth random numbers 0..1 in space."""
    q = P/step + 500; i = np.floor(q).astype(np.int64); f = q - i; f = f*f*(3 - 2*f); r = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                h = ((i[:, 0] + x)*73856093 ^ (i[:, 1] + y)*19349663 ^ (i[:, 2] + z)*83492791 ^ salt*7919) % 4096
                r = r + mason.SALT[h]*np.where(x, f[:, 0], 1 - f[:, 0])*np.where(y, f[:, 1], 1 - f[:, 1])*np.where(z, f[:, 2], 1 - f[:, 2])
    return r


def count(S, heavy=12):
    """Prints how many triangles each material and the heaviest makers have."""
    for k, s in S.items(): print(f"{k:12s} {len(s['F']):8d} triangles {len(s['V']):8d} corners")
    n = np.bincount(np.concatenate([s['W'] for s in S.values()]), minlength=len(mason.makers)); print(' | '.join(f'{mason.makers[i]} {n[i]/1000:.1f}k' for i in np.argsort(-n)[:heavy])); print('total', n.sum(), 'triangles')


def write(out, name, S, look, pictures, flat=(), glow=None, own=None, bare=(), both=()):
    """look: material -> (picture or None, roughness, metal). pictures: the folder with <picture>_color.jpg, _orm.jpg and _normal.jpg.
    Pictures in `flat` have no _normal.jpg. glow: material -> (red, green, blue) of its own light, 0 to 1, for lamps the game switches on at night.
    bare: materials without a picture whose corners need no place in one (8 bytes less for each corner; for large files).
    own: material -> name of a mesh of its own (a flag that moves); all others go into the mesh `name`.
    both: materials seen from both sides, for a sheet without thickness. A material with 'UV1' beside 'UV' gets that as its second place (TEXCOORD_1)."""
    blob, views, acc, images, textures, mats, prims = bytearray(), [], [], [], [], [], []; home = []
    def view(b, target=None):
        while len(blob) % 4: blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, **k): acc.append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    def picture(p):
        with open(os.path.join(pictures, p + '.jpg'), 'rb') as f: b = f.read()
        images.append(dict(name='Hero_' + os.path.basename(p), mimeType='image/jpeg', bufferView=view(b))); textures.append(dict(source=len(images) - 1, sampler=0)); return len(textures) - 1
    for k in look:
        if k not in S: continue
        s = S[k]; tex, rough, metal = look[k]; g = dict(name=k, pbrMetallicRoughness=dict(roughnessFactor=rough, metallicFactor=metal))
        if tex:
            g['pbrMetallicRoughness']['baseColorTexture'] = dict(index=picture(tex + '_color')); o = picture(tex + '_orm'); g['pbrMetallicRoughness']['metallicRoughnessTexture'] = dict(index=o)
            if tex not in flat: g['normalTexture'] = dict(index=picture(tex + '_normal')); g['occlusionTexture'] = dict(index=o)
        if glow and k in glow: g['emissiveFactor'] = [float(x) for x in glow[k]]
        if k in both: g['doubleSided'] = True
        home.append((own or {}).get(k, name)); mats.append(g); V, N, F, UV, C = s['V'], s['N'], s['F'], s['UV'].copy(), s['C']; P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4'); Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4'); UV[:, 1] = 1 - UV[:, 1]; U1 = s['UV1']*[1, -1] + [0, 1] if 'UV1' in s else None
        # Two corners in one spot: nobody sees such a triangle, but Unreal compares each one with all the others and stands still for an hour.
        t = P[F]; thin = (t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1)
        if thin.any(): used, F = np.unique(F[~thin], return_inverse=True); F = F.reshape(-1, 3); P, Q, UV, C = P[used], Q[used], UV[used], C[used]; U1 = U1 if U1 is None else U1[used]; print(f'{k}: {thin.sum():,} triangles without a size left out')
        col = np.concatenate([np.round(C*255), np.full((len(C), 1), 255)], 1).astype('u1')
        prims.append(dict(attributes=dict(POSITION=accessor(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(Q, 'VEC3', 5126), **({} if k in bare and not tex else dict(TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126))), **({} if U1 is None else dict(TEXCOORD_1=accessor(U1.astype('<f4'), 'VEC2', 5126))), COLOR_0=accessor(col, 'VEC4', 5121, normalized=True)), indices=accessor(F.astype('<u4').ravel(), 'SCALAR', 5125), material=len(mats) - 1))
    while len(blob) % 4: blob.append(0)
    parts = [name] + sorted(set(home) - {name})
    doc = dict(asset=dict(version='2.0', generator='baku-buildings build.py'), scene=0, scenes=[dict(nodes=list(range(len(parts))))], nodes=[dict(name=k, mesh=i) for i, k in enumerate(parts)], meshes=[dict(name=k, primitives=[p for p, h in zip(prims, home) if h == k]) for k in parts], materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(out, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(out)


def write_hull(out, name):
    """What cars bump into, beside the building: <Name>Hit.glb."""
    hit = os.path.join(os.path.dirname(os.path.abspath(out)), name + 'Hit.glb'); print(hit, mason.write_hull(hit, name + 'Hit'), 'triangles')
