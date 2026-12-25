"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, NOON, SOFT, WEST = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((.35, -.95, 48.), 12., (1, .97, .93), -1.75), ((-.6, -.6, 60.), 3., (1, .97, .94), -.95), ((-.75, .65, 45.), 12, (1, .93, .82), -1.75)
E = view.eye; K, Y = .79, -14.6 - 3.88*.79           # one unit of the solver in metres; its zero line on y
def cam(c, size, cut=None, dy=0.):
    """A camera of the solver. dy: how far the middle of the picture lies off the axis of the lens."""
    M = 2300; W, H = size; x, y, w, h = cut or (0, 0, W, H); return ((c[0]*K, c[1]*K + Y, c[2]*K, *c[3:7]), (W + 2*M, H + 2*M), (round(M + x), round(M + y - dy), w, h))
FRONT = cam((-.438, -25.874, 1.589, .010, .049, -.003, 2807.9), (1920, 4791), dy=2063.)
V = {
    'front': (*FRONT, NOON),
    'side': (*cam((25.932, -5.466, 1.235, -.832, .081, .003, 1425.7), (1920, 1280), dy=426.), SOFT),
    'street': (*cam((-1.323, -57.645, 1.021, .013, .306, .008, 2383.2), (1920, 2092), dy=276.6), SOFT),
    'above': (*cam((270.386, -235.002, 108.875, -.823, -.227, .001, 7034.2), (1748, 1225)), WEST),
    'door': E((-1.5, -26.5, 1.6), (.3, -18., 3.6), 62., (1300, 1600), NOON),
    'corner': E((17., -34., 1.6), (1., -13., 12.), 62., (1300, 1700), GAME),
    'west': E((-24., -30., 1.7), (-3., -5., 9.), 62., (1600, 1300), GAME),
    'back': E((-22., 38., 14.), (0., 8., 8.), 55., (1500, 1200), WEST),
    'spire': E((6., -52., 20.), (0., -14.6, 31.), 32., (1200, 1800), NOON),
    'tower': E((9., -40., 14.), (.5, -16., 18.), 34., (1200, 1700), NOON)}
def ground(plain):
    import bpy
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -.02)); bpy.context.object.data.materials.append(plain('land', (.13, .12, .11), .8))
if __name__ == '__main__': view.main(V, ground)
