"""Pictures from the spot where the photographer stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, LOW, SOFT = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((-.80, -.62, 24.), 12., (1, .90, .78), -1.75), ((.7, .7, 40.), 4., (1, .97, .94), -1.1)
E = view.eye
# the photograph was straightened: the camera looks level, its middle row lies 440 of 2035 pixels over the horizon, so the picture here is a part of a higher one
V = {
    'photo': ((67.18 - 30.9, -17.15 - 20.7, 1.37, -.75, 0., 0., 1519.4), (3033, 2916), (0, 0, 3033, 2035), LOW),
    'street': E((14., -58., 1.6), (2., -20., 6.), 75., (1700, 900), GAME),
    'door': E((11., -31., 1.65), (5.6, -21., 4.4), 75., (1400, 1100), GAME),
    'corner': E((-56., -34., 1.6), (-20., -14., 6.), 70., (1600, 1000), GAME),
    'back': E((44., 6., 1.6), (10., 2., 6.), 80., (1700, 900), SOFT),
    'yard': E((-29., 2.8, 1.6), (6., 5., 4.), 80., (1700, 900), SOFT),
    'above': E((60., -85., 62.), (2., 4., 3.), 55., (1800, 1100), GAME)}
def ground(plain):
    import bpy
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.012)); bpy.context.object.data.materials.append(plain('paving', (.20, .18, .165), .8))
if __name__ == '__main__': view.main(V, ground)
