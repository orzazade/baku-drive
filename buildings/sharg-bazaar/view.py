"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, MORNING, NOON, LATE = ((-.55, -.80, 33.), 12, (1, .97, .93), -1.75), ((.66, -.75, 24.), 11., (1, .95, .88), -1.75), ((.12, -.99, 56.), 11., (1, .97, .94), -1.75), ((-.45, -.89, 42.), 11., (1, .96, .91), -1.75)
E = view.eye


def solved(x, y, z, yaw, pitch, roll, f, cx, cy, size, sun):
    """A camera of the solver; cx, cy: how far the middle of the lens lies beside the middle of the picture."""
    (w, h), a, b = size, abs(cx), abs(cy); return ((x, y, z, yaw, pitch, -roll, f), (round(w + 2*a), round(h + 2*b)), (round(a - cx), round(b - cy), w, h), sun)


V = {
    'above': solved(-109.45, -101.33, 50.16, .89, -.29, .01, 1626.5, 11.8, 15.2, (1340, 921), MORNING),
    'north': solved(95.76, -34.5, 50.2, -1.14, -.35, .03, 548.1, 73., -49.3, (730, 486), GAME),
    'avenue': solved(44.88, -76.36, 1.24, -.63, .14, -.02, 1026.7, -83.7, 69.5, (1340, 871), NOON),
    'gate': solved(-3.02, -46.16, 5.09, .92, .15, .05, 678.6, 31.3, 50.9, (1600, 1067), LATE),
    'street': E((-30., -62., 1.7), (0., -30., 6.), 75., (1500, 1000), GAME),
    'corner': E((-70., -55., 1.7), (-30., -20., 6.), 70., (1500, 1000), GAME),
    'steps': E((14., -56., 1.7), (-2., -36., 6.), 70., (1500, 1000), GAME),
    'porch': E((8., -51., 1.7), (30., -42., 3.), 75., (1500, 1000), GAME),
    'terrace': E((-39., -43., 5.7), (-10., -38., 6.), 75., (1500, 1000), GAME),
    'back': E((60., 70., 30.), (0., 0., 6.), 65., (1500, 1000), GAME),
    'west': E((-95., 45., 25.), (-20., 0., 6.), 60., (1500, 1000), GAME),
    'top': E((-5., -30., 140.), (-5., -4., 0.), 48., (1500, 1200), GAME)}


def ground(plain):
    import bpy
    land = plain('land', (.10, .10, .095), .85); road = plain('road', (.055, .054, .05), .8)
    for (x0, x1, y0, y1, z, mat) in ((-400, 400, -900, 900, -.12, land), (-400, 400, -78., -50., -.10, road), (-100, -51.5, -48, 10, -.08, road)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(mat)


if __name__ == '__main__': view.main(V, ground)
