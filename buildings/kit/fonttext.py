"""Closed letters in the typeface that comes with Blender (all Azerbaijani letters): `write` sets a line on an upright wall. In the axes of the game: x to the right, y to the back, z up. First used by green-bazaar/."""
import bpy
import numpy as np
from curtain import lay

_cut = {}


def shape(text, space=1.12):
    """The line one unit high (capitals), its middle at 0, half a unit thick to both sides: points, triangles."""
    if text not in _cut:
        c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.extrude = .5; c.resolution_u = 4; c.offset = .012; c.space_character = space; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); V = np.array([v.co for v in m.vertices]); F = np.array([t.vertices for t in m.loop_triangles]); bpy.data.objects.remove(o); V[:, 0] -= (V[:, 0].min() + V[:, 0].max())/2; V[:, :2] /= .70; _cut[text] = V, F
    return _cut[text]


def write(text, at, right, high, tone, mat='HeroPaint', out=.03, most=None):
    """at: middle of the foot of the line, on the wall; right: the way it runs; it stands `out` before the wall and reaches as far into it. most: greatest length, longer lines shrink."""
    V, F = shape(text); r = np.asarray(right, float); up = np.array([0, 0, 1.]); n = np.cross(r, up); w = np.ptp(V[:, 0])*high; k = min(1., most/w) if most else 1.
    W = np.asarray(at, float) + V[:, :1]*high*k*r + V[:, 1:2]*high*k*up + V[:, 2:]*2*out*n; q = W[F]; g = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); l = np.linalg.norm(g, axis=1); ok = l > 1e-10; q = q[ok].reshape(-1, 3); g = np.repeat(g[ok]/l[ok][:, None], 3, 0)
    lay(mat, q, g, np.arange(len(q)).reshape(-1, 3), np.zeros((len(q), 2)), np.broadcast_to(np.asarray(tone, float), (len(q), 3)))
