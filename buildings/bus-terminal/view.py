"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, HIGHWAY, SOFT = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((.55, .75, 40.), 12., (1, .97, .92), -1.75), ((.3, -.9, 30.), 3., (1, .97, .94), -.95)
E = view.eye
def cam(c, size, cut=None): W, H = size; return (tuple(c), size, cut or (0, 0, W, H))
V = {
    'front': (*cam((-154.179, -7.392, 1.2, 1.5632, .270, -.0029, 1074.9), (1650, 1100)), SOFT),
    'ramp': (*cam((-164.327, 26.071, 3.3, 2.0884, .2323, .0605, 1662.5), (1650, 1101)), SOFT),
    'gate': (*cam((-284.476, 8.898, 3.43, 1.7135, .0375, .0378, 6031.1), (2571, 1714), (0, 0, 1800, 1286)), SOFT),
    'hill': (*cam((267.094, 151.934, 44.98, 4.2344, -.0603, -.014, 5220.6), (2250, 1500), (0, 450, 1800, 750)), HIGHWAY),
    'square': E((11.4, 68., 17.0), (4., 0., 20.), 78., (1800, 900), HIGHWAY),
    'squareleft': E((11.4, 68., 17.0), (75., 0., 19.), 70., (1700, 750), HIGHWAY),
    'terrace': E((60., -28., 17.), (-60., -58., 6.), 60., (1500, 1000), GAME),
    'yard': E((-60., -112., 1.7), (-10., -40., 13.), 75., (1700, 900), GAME),
    'above': E((-190., -150., 90.), (-10., 0., 8.), 55., (1700, 1100), GAME),
    'under': E((-60., -25., 10.), (0., -5., 11.), 75., (1500, 900), SOFT),
    'link': E((66., 40., 24.), (50., 0., 20.), 45., (1500, 900), HIGHWAY),
    'hall': E((3.8, 24., 16.9), (3.8, -8., 18.2), 85., (1500, 900), HIGHWAY),
    'door': E((-128., -14., 1.6), (-114., -5., 4.5), 75., (1400, 1100), GAME)}
def ground(plain):
    import bpy
    land = plain('land', (.13, .12, .11), .8)
    for size, at in (((4000, 4000), (0, -1955.2, -.02)), ((900, 14), (0, 38., 7.9)), ((4000, 2000), (0, 1045.1, 14.9))): bpy.ops.mesh.primitive_plane_add(size=1, location=at); o = bpy.context.object; o.scale = (*size, 1); o.data.materials.append(land)
if __name__ == '__main__': view.main(V, ground)
