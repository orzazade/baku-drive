"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, WEST, EAST, SOFT = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((-.9, -.42, 34.), 12., (1, .97, .92), -1.75), ((.45, -.9, 32.), 12., (1, .97, .92), -1.75), ((.7, .7, 40.), 4., (1, .97, .94), -1.1)
E = view.eye
def cam(c, size, cut=None): W, H = size; return (tuple(c), size, cut or (0, 0, W, H))
V = {
    'sea': (*cam((-263.259, -318.404, .606, .411, .098, -.002, 2649.3), (3840, 2160), (1870, 1140, 1700, 260)), WEST),
    'seaeast': (*cam((162.935, -221.876, -3.884, -.754, .042, .016, 2281.6), (2400, 1603), (740, 560, 1640, 360)), EAST),
    'court': (*cam((-3.72, -76.678, -1.351, -.017, .162, -.006, 2856.1), (2400, 1599)), EAST),
    'hall': (*cam((-1.754, -31.088, 3.0, -.026, .117, .011, 775.5), (1340, 891), (0, 130, 1340, 480)), EAST),
    'street': (*cam((101.047, 96.708, 5.254, 3.921, .126, .029, 985.1), (1340, 736)), SOFT),
    'door': E((1.5, 1.0, 1.65), (-8., 26., 4.2), 75., (1400, 1000), GAME),
    'garden': E((-60., -62., 1.6), (-62., 0., 8.), 75., (1700, 900), GAME),
    'corner': E((-140., -70., 1.6), (-96., -10., 8.), 70., (1600, 1000), GAME),
    'back': E((-120., 98., 1.6), (-60., 50., 9.), 75., (1700, 900), SOFT),
    'above': E((-190., -190., 130.), (0., 5., 5.), 55., (1800, 1100), GAME)}
def ground(plain):
    import bpy
    land = plain('land', (.16, .15, .13), .8)          # it falls to the sea, about as the real one does, earlier on the drive to the entrance court
    for x0, x1, top in ((-2500, -22.1, -56.), (-22.1, 16.15, -30.), (16.15, 2500, -56.)):
        Y = ((-2500, -5.6), (-130, -5.6), (-75, -3.), (top, -.02), (2500, -.02)); me = bpy.data.meshes.new('land')
        me.from_pydata([(x, y, z) for y, z in Y for x in (x0, x1)], [], [(2*i, 2*i + 1, 2*i + 3, 2*i + 2) for i in range(len(Y) - 1)]); o = bpy.data.objects.new('land', me); bpy.context.collection.objects.link(o); me.materials.append(land)
if __name__ == '__main__': view.main(V, ground)
