"""A small yard for road pieces: flat faces, strips along the road, boxes, tubes, and the .glb with one mesh for each piece.
x runs along the road, y away from the viewer, z up. Every face knows its outside."""
import json, os, struct
import numpy as np
from textures import SPOTS, CARVED, TILE, N as PIXELS

SHEETS = dict(Fittings=SPOTS, Carving=CARVED)
# name -> (picture, colour if there is none, roughness, metal, own light)
MATERIALS = dict(Concrete=('concrete',), Stone=('stone',), Ribbed=('ribbed',), Corrugated=('corrugated',), Enamel=('enamel',), Tile=('tile',), Granite=('granite',), Fittings=('fittings',), Carving=('carving',), Relief=('relief',), Roughcast=('roughcast',), Marble=('marble',),
                 Glow=(None, (1., 1., 1.), .4, 0., (1., 1., 1.)), GlowSign=(None, (1., 1., 1.), .4, 0., (.8, .8, .8)), Glass=(None, (.10, .15, .16), .06, 0., None))
unit = lambda v: v/max(np.linalg.norm(v), 1e-12)


class Piece:
    def __init__(s, name, what, length=None, limit=400, open=(), hit=(), **more):
        s.name, s.what, s.length, s.limit, s.open, s.hit, s.more, s.parts = name, what, length, limit, list(open), list(hit), more, {}

    def face(s, pts, mat, col=1., uv=None, n=None, shift=(0., 0.)):
        """Three or four corners, seen from outside against the clock. col: number, colour, or function of the corner. n: one direction for each corner."""
        P = np.array(pts, float); g = np.zeros(3)
        for a, b in zip(P, np.roll(P, -1, 0)): g += np.cross(a, b)
        if np.linalg.norm(g) < 1e-9: return
        g = unit(g); k = int(np.argmax(np.abs(g) + (.02, .01, 0)))
        if uv is None:
            a = (np.stack([P[:, 1]*np.sign(g[0]), P[:, 2]], 1), np.stack([-P[:, 0]*np.sign(g[1]), P[:, 2]], 1), np.stack([P[:, 0], P[:, 1]*np.sign(g[2])], 1))[k]; uv = (a + shift)/TILE
        c = [col(p) if callable(col) else col for p in P]; c = np.array([np.broadcast_to(np.asarray(q, float), 3) for q in c])
        q = s.parts.setdefault(mat, dict(V=[], N=[], UV=[], C=[], F=[], n=0)); q['V'].append(P); q['N'].append(np.tile(g, (len(P), 1)) if n is None else np.array([unit(np.asarray(v, float)) for v in n])); q['UV'].append(np.array(uv, float)); q['C'].append(np.clip(c, 0, 1))
        q['F'] += [(q['n'], q['n'] + i, q['n'] + i + 1) for i in range(1, len(P) - 1)]; q['n'] += len(P)

    def spot(s, pts, name, mat='Fittings', col=1., part=(0., 0., 1., 1.), up=False, **k):
        """Lays one thing of a sheet on a face: corners lower left, lower right, upper right, upper left. up turns the strip on its end."""
        x0, y0, x1, y1 = np.array(SHEETS[mat][name], float)/PIXELS; a, b, c, d = part; x0, x1, y0, y1 = x0 + (x1 - x0)*a, x0 + (x1 - x0)*c, y0 + (y1 - y0)*b, y0 + (y1 - y0)*d
        s.face(pts, mat, col, [(x0, y1), (x0, y0), (x1, y0), (x1, y1)] if up else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)

    def plain(s, pts, name, col=1., **k):
        """A face in one of the plain paints of the sheet."""
        x0, y0, x1, y1 = np.array(SPOTS[name], float)/PIXELS; P = np.array(pts, float); e = np.ptp(P, 0); a, b = np.argsort(-e)[:2]; m = min(1., .9/max(e[a], 1e-6)); q = (P - P.min(0))*m; t = min(x1 - x0, y1 - y0)*.8
        s.face(pts, 'Fittings', col, np.stack([(x0 + x1)/2 - t/2 + q[:, a]*t, (y0 + y1)/2 - t/2 + q[:, b]*t], 1), **k)

    def strip(s, axis, line, along, mats, col=1., skip=(), soft=(), shift=(0., 0.), turn=False):
        """Draws a line of points along an axis. axis 'x': line in (y, z), going up faces -Y, going back faces up. 'y': line in (x, z), going +x faces down. 'z': line in (x, y), going +x faces -Y.
        mats: a material for all or for each part of the line. skip: (station, part) left open. soft: parts that are rounded edges. along: stations, rising."""
        at = {'x': lambda t, p: (t, p[0], p[1]), 'y': lambda t, p: (p[0], t, p[1]), 'z': lambda t, p: (p[0], p[1], t)}[axis]; m = len(line) - 1; mats = [mats]*m if isinstance(mats, str) else mats; cols = col if isinstance(col, list) else [col]*m
        e = np.array({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis], float); f = -1 if (axis == 'z') != turn else 1; G = [unit(f*np.cross(e, np.array(at(0, line[i + 1])) - at(0, line[i]))) for i in range(m)]
        for i in range(m):
            if mats[i] is None: continue
            a, b = (G[i - 1] if i in soft and i else G[i]), (G[i + 1] if i in soft and i < m - 1 else G[i])
            for j in range(len(along) - 1):
                if (j, i) in skip: continue
                t, u = along[j], along[j + 1]; q, n = [at(t, line[i]), at(u, line[i]), at(u, line[i + 1]), at(t, line[i + 1])], [a, a, b, b]
                if f < 0: q, n = q[::-1], n[::-1]
                if mats[i].startswith('+'): s.plain(q, mats[i][1:], cols[i], n=n)
                else: s.face(q, mats[i], cols[i], n=n, shift=shift)

    def box(s, lo, hi, mat, skip='', col=1., spots={}):
        """skip: faces nobody sees, as 'x-', 'z+' ... mat '+steel' is a plain paint of the sheet. spots: face -> thing on the sheet."""
        (a, b, c), (d, e, f) = lo, hi
        for k, q in {'y-': [(a, b, c), (d, b, c), (d, b, f), (a, b, f)], 'y+': [(d, e, c), (a, e, c), (a, e, f), (d, e, f)], 'x-': [(a, e, c), (a, b, c), (a, b, f), (a, e, f)], 'x+': [(d, b, c), (d, e, c), (d, e, f), (d, b, f)], 'z+': [(a, b, f), (d, b, f), (d, e, f), (a, e, f)], 'z-': [(a, e, c), (d, e, c), (d, b, c), (a, b, c)]}.items():
            if k in skip: continue
            if k in spots: s.spot(q, spots[k], col=col)
            elif mat[0] == '+': s.plain(q, mat[1:], col)
            else: s.face(q, mat, col)

    def tube(s, a, b, r, n, mat, col=1., caps=(False, False), r2=None, inside=False, turn=.5):
        """A round bar from a to b with n sides."""
        a, b = np.array(a, float), np.array(b, float); w = unit(b - a); u = unit(np.cross(w, (0, 0, 1) if abs(w[2]) < .9 else (0, 1, 0))); v = np.cross(w, u); r2 = r if r2 is None else r2
        T = [(i + turn)*2*np.pi/n for i in range(n + 1)]; T[-1] = T[0]; D = [u*np.cos(t) + v*np.sin(t) for t in T]; L = np.linalg.norm(b - a); put = (lambda q, **k: s.plain(q, mat[1:], col, **k)) if mat[0] == '+' else None
        for i in range(n):
            q = [a + D[i]*r, a + D[i + 1]*r, b + D[i + 1]*r2, b + D[i]*r2]; m = [D[i], D[i + 1], D[i + 1], D[i]]
            if inside: q, m = q[::-1], [-x for x in m[::-1]]
            if put: put(q, n=m)
            else: t = 2*np.pi*max(r, r2)/n/TILE; uv = [(i*t, a@w/TILE), (i*t + t, a@w/TILE), (i*t + t, (a@w + L)/TILE), (i*t, (a@w + L)/TILE)]; s.face(q, mat, col, uv[::-1] if inside else uv, n=m)
        for on, p, k, rr in ((caps[0], a, -1, r), (caps[1], b, 1, r2)):
            if on: q = [p + d*rr for d in D[:n]][::k]; put(q) if put else s.face(q, mat, col)

    def ball(s, c, r, mat, col=1., n=6, m=3, cut=0.):
        """A round ball; cut leaves away its foot."""
        c = np.array(c, float); H = np.linspace(-np.pi/2 + cut, np.pi/2, m + 1); p = lambda h, t: np.array([np.cos(h)*np.cos(t), np.cos(h)*np.sin(t), np.sin(h)]) if abs(h) < np.pi/2 - 1e-9 else np.array([0, 0, np.sign(h)])
        for h, g in zip(H, H[1:]):
            for i in range(n):
                t, u = 2*np.pi*i/n, 2*np.pi*((i + 1) % n)/n; d = [p(h, t), p(h, u), p(g, u), p(g, t)]
                d = d[1:] if abs(h) > np.pi/2 - 1e-9 else d[:3] if abs(g) > np.pi/2 - 1e-9 else d; q = [c + r*e for e in d]
                s.face(q, mat, col, n=d) if mat[0] != '+' else s.plain(q, mat[1:], col, n=d)

    def iron(s, path, w=.03, d=.02, y=0., mat='+dark', col=1., ends=True, flat=False):
        """A flat bar bent along a path in the (x, z) plane, w high and d thick. A closed path ends where it began. flat: a leaf without thickness, seen from both sides."""
        if flat: d = 0.
        P = np.array(path, float); shut = np.allclose(P[0], P[-1]); T = np.diff(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; M = []
        for i in range(len(P)):
            a = T[i - 1] if i else (T[-1] if shut else T[0]); b = T[i] if i < len(T) else (T[0] if shut else T[-1]); t = unit(a + b); M.append(np.array([-t[1], t[0]])*w/2/max(t@a, .5))
        A, B = P + M, P - M; q3 = lambda p, y: (p[0], y, p[1])
        for i in range(len(P) - 1):
            j = i + 1; a, b, c, e = A[i], A[j], B[j], B[i]
            for q in (([q3(e, y - d/2), q3(c, y - d/2), q3(b, y - d/2), q3(a, y - d/2)], [q3(c, y + d/2), q3(e, y + d/2), q3(a, y + d/2), q3(b, y + d/2)], [q3(a, y - d/2), q3(b, y - d/2), q3(b, y + d/2), q3(a, y + d/2)], [q3(e, y + d/2), q3(c, y + d/2), q3(c, y - d/2), q3(e, y - d/2)])[:2 if flat else 4]): s.plain(q, mat[1:], col)
        if ends and not shut and not flat:
            for i, f in ((0, 1), (-1, -1)): q = [q3(A[i], y - d/2), q3(A[i], y + d/2), q3(B[i], y + d/2), q3(B[i], y - d/2)]; s.plain(q[::f], mat[1:], col)

    def done(s):
        """Arrays for each material, equal corners joined."""
        for k, q in s.parts.items():
            if not isinstance(q['V'], list): continue
            V, n, UV, C = (np.concatenate(q[i]) for i in ('V', 'N', 'UV', 'C')); F = np.array(q['F'], np.int64)
            key = np.round(np.concatenate([V*1e4, n*1e3, UV*1e4, C*255], 1)).astype(np.int64); _, a, b = np.unique(key, axis=0, return_index=True, return_inverse=True); q.update(V=V[a], N=n[a], UV=UV[a], C=C[a], F=b.ravel()[F])
        return s

    def triangles(s): return sum(len(q['F']) for q in s.parts.values())
    def points(s): return np.concatenate([q['V'] for q in s.parts.values()])


def write(out, pieces, pictures):
    """One mesh and one node for each piece, all at the origin; materials and pictures are shared."""
    blob, views, acc, images, textures, mats = bytearray(), [], [], [], [], []; used = [k for k in MATERIALS if any(k in p.parts for p in pieces)]
    def view(b, target=None):
        while len(blob) % 4: blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(views) - 1
    def accessor(a, kind, comp, target, **k): acc.append(dict(bufferView=view(a.tobytes(), target), componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    def picture(p):
        with open(os.path.join(pictures, p + '.jpg'), 'rb') as f: b = f.read()
        images.append(dict(name='Tunnel_' + p, mimeType='image/jpeg', bufferView=view(b))); textures.append(dict(source=len(images) - 1, sampler=0)); return len(textures) - 1
    for k in used:
        m = MATERIALS[k]
        if m[0]: c, n, o = (picture(m[0] + e) for e in ('_color', '_normal', '_orm')); mats.append(dict(name=k, pbrMetallicRoughness=dict(baseColorTexture=dict(index=c), metallicRoughnessTexture=dict(index=o), roughnessFactor=1., metallicFactor=1.), normalTexture=dict(index=n), occlusionTexture=dict(index=o)))
        else: mats.append(dict(name=k, pbrMetallicRoughness=dict(baseColorFactor=[*m[1], 1.], roughnessFactor=m[2], metallicFactor=m[3]), **({'emissiveFactor': list(m[4])} if m[4] else {})))
    meshes = []
    for p in pieces:
        prims = []
        for k in used:
            if k not in p.parts: continue
            q = p.parts[k]; turn = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('<f4'); P = turn(q['V']) + 0.; UV = q['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]; col = np.concatenate([np.round(q['C']*255), np.full((len(P), 1), 255)], 1).astype('u1')
            at = dict(POSITION=accessor(P, 'VEC3', 5126, 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=accessor(turn(q['N']) + 0., 'VEC3', 5126, 34962), TEXCOORD_0=accessor(UV.astype('<f4'), 'VEC2', 5126, 34962), COLOR_0=accessor(col, 'VEC4', 5121, 34962, normalized=True))
            prims.append(dict(attributes=at, indices=accessor(q['F'].astype('<u4').ravel(), 'SCALAR', 5125, 34963), material=used.index(k)))
        meshes.append(dict(name=p.name, primitives=prims))
    while len(blob) % 4: blob.append(0)
    doc = dict(asset=dict(version='2.0', generator='baku-buildings build.py'), scene=0, scenes=[dict(nodes=list(range(len(meshes))))], nodes=[dict(name=m['name'], mesh=i) for i, m in enumerate(meshes)], meshes=meshes, materials=mats, images=images, textures=textures, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(out, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
    return os.path.getsize(out)
