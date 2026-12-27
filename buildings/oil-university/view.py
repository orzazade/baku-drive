"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure. South is (.93, -.36) here, west (-.36, -.93)
NOON, WEST, DUSK, GREY, NORTH = ((.93, -.45, 45.), 5.2, (1, .97, .93), -.75), ((-.20, -.95, 35.), 5.2, (1, .96, .91), -.75), ((-.5, -.8, 20.), .8, (1, .9, .8), .3), ((.5, -.8, 50.), .5, (1, 1, 1), .1), ((-.90, -.42, 28.), 5.2, (1, .97, .93), -.75)
E = view.eye
def solved(x, y, z, yaw, pitch, roll, f, _, size, sun):
    """A solved camera. The solver's zero lies 1.61 lower, and its front 3.47 further back than that of the map."""
    return ((x, y - 3.47, z - 1.61, yaw, pitch, roll, f), size, (0, 0, *size), sun)
V = {
    'j22': solved(-89.731, -61.112, 3.057, 1.079, .337, .056, 1585., 0, (1920, 1280), GREY), 'n24': solved(-87.066, -63.647, 3.21, 1.014, .064, .001, 1375., 0, (1920, 1168), NOON),
    'a05': solved(-80.564, -81.691, 3.134, .869, .302, .002, 1428., 0, (1920, 1040), NORTH), 's16': solved(79.47, -77.531, 2.536, -.969, .279, -.007, 1484., 0, (1920, 1280), DUSK),
    'aer': solved(-7.399, -198.82, 81.78, .045, -.104, .045, 1647., 0, (1920, 1440), GREY), 'sq': solved(-90.398, 108.201, 8.804, 3.171, -.125, -.016, 3375., 0, (3840, 2161), NORTH),
    'street': E((4., -107., .6), (2., -67., 7.5), 74., (1800, 1100), WEST), 'portal': E((29.6, -80., .7), (29., -67., 4.), 62., (1300, 1300), WEST), 'gable': E((33., -96., 6.), (29., -67., 17.), 36., (1400, 1100), WEST),
    'door': E((-73., -56., 1.6), (-59., -56.5, 5.), 74., (1400, 1300), NORTH), 'corner': E((-86., -92., 1.6), (-56., -66., 11.), 56., (1500, 1300), WEST), 'side': E((92., -10., .4), (59., -12., 6.), 84., (1800, 1000), NOON), 'round': E((88., 92., 1.), (54., 60., 8.), 50., (1500, 1100), NOON),
    'square': E((-72., 74., 1.6), (-32., 30., 10.), 76., (1800, 1100), NORTH), 'north': E((22., 84., 1.6), (20., 50., 10.), 86., (1800, 1100), NOON),
    'carved': E((29.4, -76., 1.2), (29., -67., 4.3), 34., (1400, 1000), WEST), 'columns': E((4., -84., 3.), (2.6, -67., 6.6), 26., (1200, 1200), WEST),
    'carts': E((-4., 56., 1.6), (-6.7, 37., 4.), 60., (1300, 1100), NORTH),
    'nook': E((-40., -100., 45.), (-49., -60., 21.), 30., (1200, 900), WEST),
    'above': E((-95., -140., 85.), (0., -10., 6.), 50., (1800, 1300), WEST), 'behind': E((90., 120., 80.), (0., -5., 6.), 52., (1800, 1300), NOON), 'top': E((0., -2., 330.), (0., -1.9, 0.), 26., (1300, 1400), NOON), 'yard': E((22., -6.5, 30.), (-10., 4., 5.), 80., (1500, 1200), NOON)}


def ground(plain):
    """Paving that falls to the south corner as measured, the road a little darker."""
    import bpy
    from shape import ground as z
    P = [(-400, -400, 0), (-50, -400, 0), (60, -400, -1.7), (400, -400, -1.7), (-400, -67, 0), (-50, -67, 0), (60, -67, -1.7), (400, -67, -1.7), (-400, 60, 0), (40, 60, 0), (60, 60, -.68), (400, 60, -.68), (-400, 500, 0), (40, 500, 0), (60, 500, -.68), (400, 500, -.68)]
    F = [(i + 4*j, i + 1 + 4*j, i + 5 + 4*j, i + 4 + 4*j) for j in range(3) for i in range(3)]; me = bpy.data.meshes.new('ground'); me.from_pydata([(x, y, h - .02) for x, y, h in P], [], F); o = bpy.data.objects.new('ground', me); bpy.context.collection.objects.link(o); me.materials.append(plain('paving', (.15, .15, .155), .8))


if __name__ == '__main__': view.main(V, ground)
