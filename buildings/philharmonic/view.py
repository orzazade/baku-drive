"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
STREET, EVE, FRONT, SOFT, GAME = ((.80, -.52, 48.), 12., (1, .96, .90), -1.75), ((.70, -.72, 16.), 11., (1, .84, .62), -1.25), ((-.30, -.95, 45.), 12., (1, .95, .87), -1.75), ((.3, .9, 40.), 5., (1, .97, .94), -1.2), ((.72, -.60, 33.), 12., (1, .97, .93), -1.75)
E = view.eye
V = {
    'corner': ((61.216, -39.560, 3.115, -0.9935, 0.2101, -0.0081, 1644.4), (1920, 1280), (0, 0, 1920, 1280), STREET),
    'corner2': ((75.744, -51.791, 5.705, -0.8681, 0.1130, -0.0147, 2120.9), (1920, 1358), (0, 0, 1920, 1358), EVE),
    'front': ((-19.540, -52.669, 1.252, 0.5899, 0.3815, -0.0453, 1639.0), (1920, 1280), (0, 0, 1920, 1280), FRONT),
    'entrance': ((-29.6, -49.9, 1.65, 0.5024, 0.1963, -0.0014, 1637.4), (1920, 1275), (0, 0, 1920, 1275), SOFT),
    'garden': ((-0.183, 88.064, -2.011, 3.1196, 0.2327, -0.0049, 4669.2), (1920, 1491), (0, 0, 1920, 1491), SOFT),
    'rear': ((44.522, 59.887, -4.579, -2.3839, 0.2615, -0.0268, 1331.2), (1920, 1028), (0, 0, 1920, 1028), SOFT),
    'rear2': ((46.975, 72.527, -6.495, -2.4747, 0.2450, -0.0563, 1682.2), (1920, 1280), (0, 0, 1920, 1280), ((.75, .45, 50.), 12., (1, .96, .90), -1.75)),
    'park': ((-71.205, 82.459, -0.387, 2.5077, 0.1377, 0.0019, 2313.9), (1024, 876), (0, 0, 1024, 876), ((-.8, .4, 40.), 12., (1, .95, .87), -1.75)),
    'street': E((48., -52., 1.6), (6., -14., 11.), 62., (1920, 1200), GAME),
    'door': E((-26.2, -48.4, 1.6), (-23.0, -40.5, 2.7), 55., (1600, 1200), GAME),
    'wall': E((40.5, -14., .4), (31., -4., 4.6), 66., (1600, 1200), GAME),
    'above': E((58., -78., 62.), (0., 0., 4.), 50., (1800, 1300), GAME),
    'above2': E((62., 88., 58.), (0., 8., 2.), 48., (1800, 1300), ((.75, .45, 45.), 12., (1, .96, .90), -1.75))}
def ground(plain):
    import bpy, land
    V, F = land.sheet(); me = bpy.data.meshes.new('land'); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(plain('land', (.10, .10, .10), .85)); o = bpy.data.objects.new('land', me); bpy.context.scene.collection.objects.link(o)


if __name__ == '__main__': view.main(V, ground)
