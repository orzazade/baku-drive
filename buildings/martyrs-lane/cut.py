"""Clean cuts through big stones: closed bodies, Blender's exact cutting, and slabs with holes of any shape."""
import bpy, bmesh
import numpy as np
from mathutils.geometry import tessellate_polygon


def body(V, F, name='b'):
    """A Blender object from corners and faces (faces against the clock, seen from outside)."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def prism(P, z0, z1, put=lambda x, y, z: (x, y, z)):
    """An outline (against the clock) drawn from z0 to z1; put() sets it where it belongs (it must not mirror)."""
    n = len(P); V = [put(x, y, z0) for x, y in P] + [put(x, y, z1) for x, y in P]; return V, [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]


def pipe(A, B, z0, z1):
    """Between an outer and an inner outline with as many corners."""
    n = len(A); V = [(*p, z) for z in (z0, z1) for O in (A, B) for p in O]; F = []
    for i in range(n): j = (i + 1) % n; F += [(i, j, 2*n + j, 2*n + i), (n + j, n + i, 3*n + i, 3*n + j), (2*n + i, 2*n + j, 3*n + j, 3*n + i), (j, i, n + i, n + j)]
    return V, F


def cut(solid, tools, levels=(), across=()):
    """solid minus every tool, then sliced at the heights `levels` (and at planes (point, normal)) so that shade has corners to sit on. Gives corners and triangles."""
    o = body(*solid); T = [body(*t) for t in tools]
    for t in T: m = o.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = t
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); b = bmesh.new(); b.from_mesh(e.to_mesh()); e.to_mesh_clear(); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-4)
    for c, n in [((0, 0, z), (0, 0, 1)) for z in levels] + list(across): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=c, plane_no=n, dist=1e-5)
    bmesh.ops.triangulate(b, faces=b.faces[:]); b.verts.index_update(); V = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
    for x in [o] + T: me = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(me)
    a = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); return V, F[a > 1e-9]


def pierced(cells, wide, t):
    """An upright strip of stone, thick from y = 0 (front) to y = t, x from -wide/2 to wide/2. cells: (z0, z1, holes), one on top of the other; holes are outlines in (x, z) that neither touch nor cross. Corners and triangles."""
    V, F, k = [], [], 0; area = lambda l: sum(l[i - 1][0]*l[i][1] - l[i][0]*l[i - 1][1] for i in range(len(l)))
    for q, (z0, z1, holes) in enumerate(cells):
        L = [[(-wide/2, z0), (wide/2, z0), (wide/2, z1), (-wide/2, z1)]] + [list(h) if area(h) > 0 else list(h)[::-1] for h in holes]; P = np.array([p for l in L for p in l], float); n = len(P); T = np.array(tessellate_polygon([[(x, z, 0) for x, z in l] for l in L])); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
        s = (b[:, 0] - a[:, 0])*(c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1])*(c[:, 0] - a[:, 0]); T = np.where((s > 0)[:, None], T, T[:, ::-1])[np.abs(s) > 1e-10]; o = 0*P[:, 0]; V.append(np.concatenate([np.stack([P[:, 0], o, P[:, 1]], 1), np.stack([P[:, 0], o + t, P[:, 1]], 1)])); F += [T + k, T[:, ::-1] + n + k]; m = 0
        assert abs(np.abs(s).sum() - area(L[0]) + sum(area(l) for l in L[1:])) < 1e-6, 'holes touch'
        for h, l in enumerate(L):
            i = m + np.arange(len(l)); j = np.roll(i, -1); m += len(l)
            if h == 0: e = [1, 3] + [0]*(q == 0) + [2]*(q == len(cells) - 1); i, j = i[e], j[e]
            else: i, j = j, i
            F += [np.stack([i, j, j + n], 1) + k, np.stack([i, j + n, i + n], 1) + k]
        k += 2*n
    return np.concatenate(V), np.concatenate(F)
