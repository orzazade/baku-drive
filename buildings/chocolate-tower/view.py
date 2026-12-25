"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]     square, park: photographs from the square across the avenue; yard: from the garden; roof: down into the garden"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
GAME, PHOTO, YARD = ((-.55, -.80, 33.), 12, (1, .97, .93), -1.75), ((.62, -.78, 48.), 12, (1, .97, .93), -1.75), ((.75, .55, 48.), 12, (1, .97, .93), -1.75)
E = view.eye
V = {
    'square': ((178.4192, -116.2394, 5.0978, -1.0453, .0633, -.0094, 2614.03), (1200, 1886), (0, 0, 1200, 1600), PHOTO),
    'park': ((202.7138, -151.4237, 2.3114, -1.2117, .022, .0001, 879.69), (1024, 785), (0, 0, 1024, 768), PHOTO),
    'yard': E((34., 31., 10.2), (-6., 0., 27.), 92., (1024, 768), YARD), 'yard2': E((-2., 24., 10.2), (-19., 9., 20.), 70., (1024, 768), YARD), 'roof': E((23., -14.8, 52.), (12., 16., 8.), 74., (1200, 1000), YARD),
    'street': E((14., -78., 1.6), (0., -38., 30.), 70., (1200, 1500), GAME), 'door': E((8., -58., 1.6), (-3., -38., 6.), 66., (1500, 1000), GAME), 'corner': E((-75., -95., 1.6), (-10., -10., 36.), 52., (1200, 1400), GAME),
    'back': E((-120., 130., 8.), (-10., 0., 34.), 40., (1300, 1200), GAME), 'top': E((150., -190., 130.), (0., 0., 30.), 32., (1500, 1200), GAME), 'near': E((26., -56., 34.), (12., -38., 38.), 50., (1300, 1300), GAME), 'ramp': E((75., -62., 1.7), (34., -14., 6.), 48., (1500, 900), GAME)}


def ground(plain):
    import bpy
    for z, s, c, name in ((-.02, 900, (.16, .16, .15), 'street'),): bpy.ops.mesh.primitive_plane_add(size=s, location=(0, 0, z)); bpy.context.object.data.materials.append(plain(name, c, .9))


if __name__ == '__main__': view.main(V, ground)
