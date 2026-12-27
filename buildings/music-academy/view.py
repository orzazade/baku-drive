"""Pictures from the spots where the photographers stood, found by the solver (front, slant, corner, porch), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
GAME, DULL = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((.2, -.9, 60.), .9, (1, .99, .97), -.25)
def photo(x, y, z, *r): return (1 + (x - 1)*.98, -22.30 + (y + 22.55)*.98, z*.98 - .10, *r)          # from the solver's metres to those of shape.py
V = {
    'front': (photo(1.1672, -66.5792, 2.3111, .0286, .2901, .0067, 992.8), (1280, 826), (0, 0, 1280, 826), DULL),
    'slant': (photo(-7.9688, -53.3816, .9809, .2962, .2378, -.0131, 1241.3), (1280, 960), (0, 0, 1280, 960), DULL),
    'wing': (photo(18.9622, -56.5866, 1.5196, -.7251, .1391, .0182, 1864.5), (1200, 600), (0, 0, 1200, 600), GAME),
    'porch': (photo(-7.7061, -48.9347, 1.5572, .4063, .2294, -.0568, 2586.1), (1920, 1440), (0, 0, 1920, 1440), ((.35, -.9, 48.), 4.5, (1, .97, .92), -.7)),
    'corner': (photo(-53.3034, -25.5863, 1.4921, 1.2395, .4693, .1315, 7851.9), (4002, 2667), (0, 0, 4002, 2667), DULL),
    'walk': eye((-22., -58., 1.6), (5., -26., 8.), 72, (1920, 1200), GAME),
    'door': eye((3.6, -31.5, 1.7), (1., -22.3, 4.6), 74, (1500, 1500), GAME),
    'side': eye((-54., -38., 1.6), (-34., -8., 7.), 74, (1920, 1200), GAME),
    'right': eye((58., -30., 1.6), (36., -6., 7.), 74, (1920, 1200), GAME),
    'monument': eye((-6., -47., 1.6), (1.1, -37.2, 3.4), 40, (1400, 1500), GAME),
    'above': eye((-70., -95., 75.), (0., -4., 6.), 46, (1920, 1300), GAME)}


def ground(plain):
    """Street, paving and the beds before the wings."""
    import bpy
    def plane(name, col, x0, x1, y0, y1, z, rough=.85): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(plain(name, col, rough))
    plane('road', (.075, .077, .085), -900, 900, -900, 900, -.80); plane('pavement', (.36, .335, .31), -46, 48, -59, -46.1, -.70)
    for a, b, c, d in ((-46, -14.9, -46.1, 40), (16.9, 48, -46.1, 40), (-14.9, 16.9, -30.9, 40)): plane('side', (.36, .335, .31), a, b, c, d, -.012)
    import plan          # firs and planes of ground.json as plain cones and balls
    for k, x, y in plan.TREES:
        h = 9. if k == 'cone' else 8.; f = bpy.ops.mesh.primitive_cone_add if k == 'cone' else bpy.ops.mesh.primitive_uv_sphere_add
        f(**(dict(vertices=14, radius1=1.7, depth=h, location=(x, y, h/2 + .4)) if k == 'cone' else dict(radius=3.4, location=(x, y, 7.5)))); bpy.context.object.data.materials.append(plain('tree', (.022, .036, .018) if k == 'cone' else (.06, .10, .025), .9))


if __name__ == '__main__': view.main(V, ground)
