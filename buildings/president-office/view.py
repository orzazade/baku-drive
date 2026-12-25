"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SIDE, SOFT = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((-.75, -.55, 45.), 12., (1, .96, .9), -1.75), ((-.3, -.9, 55.), 5., (1, .97, .94), -1.1)
E = view.eye
V = {
    'gate': ((30.9703, -240.8596, -7.7736, -.1419, .1412, -.0012, 1884.81), (1280, 848), (300, 230, 680, 380), SIDE),
    'oldcity': ((296.6455, -129.2469, 8.0812, -1.2822, .0952, .0059, 1909.01*2), (2560, 2206), (1400, 920, 700, 600), SIDE),
    'azneft': ((65.4965, -476.9535, -28.7988, -.5229, .1817, .056, 869.39*4), (5120, 3840), (3520, 1960, 920, 560), SOFT),
    'street': E((-30., -52., 1.7), (4., -13., 21.), 74., (1700, 1300), GAME),
    'door': E((3., -36., 1.7), (-1., -13., 7.), 70., (1500, 1300), GAME),
    'corner': E((82., -52., 1.7), (30., -8., 22.), 60., (1300, 1500), SIDE),
    'near': E((8., -62., 34.), (18., -13., 38.), 40., (1500, 1300), GAME),
    'hill': E((-40., 90., 30.), (0., 4., 24.), 56., (1600, 1200), ((-.7, .5, 35.), 12, (1, .97, .93), -1.75)),
    'above': E((-70., -95., 95.), (0., -2., 18.), 46., (1700, 1300), GAME)}
def ground(plain):
    """The city lies lower than the house: for the far photographs (gate, azneft, oldcity) the land is taken 31 m down. Call those apart from the others."""
    import bpy
    z = -31. if set(sys.argv) & {'gate', 'azneft', 'oldcity'} else -.02
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, z)); bpy.context.object.data.materials.append(plain('land', (.10, .10, .10), .8))
if __name__ == '__main__': view.main(V, ground)
