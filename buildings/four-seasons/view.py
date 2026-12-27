"""Pictures from the spots where the photographers stood, found by the solver (race, metro, square, old_city), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import importlib.util; _s = importlib.util.spec_from_file_location('eyes', os.path.join(os.path.dirname(here), 'kit', 'view.py')); view = importlib.util.module_from_spec(_s); _s.loader.exec_module(view)      # this file has the same name
eye = view.eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, EVE, SOFT, WEST = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((-1., .22, 30.), 5.2, (1, .93, .84), -.75), ((-.3, -.9, 60.), 2.2, (1, .98, .95), -.35), ((.45, .9, 24.), 5.2, (1, .92, .80), -.75)
V = {
    'race': ((-94.01, -102.66, 6.42, 0.6865, -0.0096, -0.0273, 1349.7), (1900, 1292), (480, 40, 1000, 740), EVE),
    'metro': ((-34.61, -102.72, 0.91, 0.2097, 0.1892, -0.0090, 1443.1), (1920, 1080), (400, 0, 1520, 740), SOFT),
    'square': ((-136.41, -34.72, -0.49, 1.6141, 0.1831, 0.0119, 2238.3), (1920, 1211), (0, 0, 760, 1060), GAME),
    'old_city': ((54.41, 473.64, 46.02, 3.2499, -0.0552, 0.0007, 7642.5), (1920, 1440), (180, 200, 1640, 420), WEST),
    'street': eye((-24., -62., 1.6), (-14., -22., 14.), 78, (1920, 1200), GAME),
    'driver': eye((-52., -40., 1.25), (-30., -24., 6.), 70, (1920, 1080), GAME),
    'door': eye((-13.4, -33.5, 1.6), (-13.4, -22., 5.4), 66, (1200, 1500), GAME),
    'corner': eye((-66., -46., 1.6), (-41., -17., 13.), 70, (1500, 1700), GAME),
    'windows': eye((-26., -46., 9.), (-26., -21., 22.), 40, (1600, 1200), GAME),
    'dome': eye((-62., -40., 40.), (-41., -17., 38.), 34, (1300, 1500), GAME),
    'gap': eye((14., -62., 1.6), (25., -10., 14.), 62, (1500, 1300), GAME),
    'wing': eye((62., -64., 1.6), (36., -20., 16.), 66, (1700, 1300), GAME),
    'terrace': eye((-84., -34., .2), (-50., -8., 5.), 62, (1920, 1200), GAME),
    'arches': eye((-44., -46., 1.3), (-28., -24., 7.5), 62, (1700, 1300), GAME),
    'back': eye((-50., 72., 12.), (-10., 20., 18.), 66, (1920, 1200), WEST),
    'north': eye((95., 58., 14.), (40., 5., 16.), 56, (1700, 1200), WEST),
    'above': eye((-95., -105., 88.), (0., 0., 16.), 44, (1920, 1300), GAME)}


def ground(plain):
    """The land one to two metres under the pavement, the avenue, and ground.json on it."""
    import bpy, surround
    from ground import AT, TURN
    for name, col, x, y, sx, sy, z in (('road', (.085, .085, .09), 0, 0, 1600, 1600, -1.6), ('avenue', (.085, .085, .09), 25, -36, 160, 22, -.16)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, 1); o.data.materials.append(plain(name, col, .8))
    surround.show(plain, here, AT, TURN, level=-.9 if 'square' in sys.argv else -.03)      # that photographer stood lower than the pavement


if __name__ == '__main__': view.main(V, ground)
