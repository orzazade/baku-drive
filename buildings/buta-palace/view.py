"""Pictures from the spot where the photographer stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]     road: the photograph of 17 August 2013 from across the road"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
GAME, EVENING, NOON = ((-.55, -.80, 33.), 12, (1, .97, .93), -1.75), ((-.97, -.22, 24.), 12, (1, .93, .82), -1.6), ((-.35, -.93, 48.), 12, (1, .97, .93), -1.75)
E = view.eye
V = {
    'road': ((-110.4009, -90.5243, 2.446, 1.0089, .0673, .0222, 3664.23), (2701, 1421), (0, 150, 2701, 1050), EVENING),
    'lawn': E((-52., -98., 1.8), (-4., -48., 6.), 62., (1600, 800), NOON), 'street': E((14., -90., 1.6), (2., -48., 7.), 62., (1500, 900), GAME), 'door': E((-5., -59.4, 1.6), (.5, -48., 6.5), 74., (1300, 1200), GAME),
    'corner': E((-62., -72., 1.6), (-33., -44., 6.), 52., (1500, 900), GAME), 'side': E((-86., 6., 1.6), (-32., 2., 8.), 56., (1500, 900), GAME), 'back': E((70., 95., 1.7), (6., 30., 8.), 52., (1500, 900), GAME), 'top': E((-120., -150., 75.), (0., -6., 6.), 40., (1500, 1000), GAME)}


def ground(plain):
    import bpy
    for z, s, c, name in ((-.02, 900, (.13, .14, .10), 'land'),): bpy.ops.mesh.primitive_plane_add(size=s, location=(0, 0, z)); bpy.context.object.data.materials.append(plain(name, c, .9))


if __name__ == '__main__': view.main(V, ground)
