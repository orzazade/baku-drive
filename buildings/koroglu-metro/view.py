"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, GREY, LOW = ((-.55, -.80, 33.), 12, (1, .97, .93), -1.75), ((-.95, -.3, 45.), 1., (1, .98, .96), -1.2), ((.9, -.43, 22.), 9., (1, .95, .88), -1.75)
E = view.eye


def solved(x, y, z, yaw, pitch, roll, f, size, sun): w, h = size; return ((x, y, z, yaw, pitch, roll, f), (w, h), (0, 0, w, h), sun)


V = {
    'entrance': solved(-28.6, 31.8, 1.6, 2.596, .139, .021, 1090.6, (1340, 935), GREY),
    'square': solved(-77.1, 5.5, 1.54, 1.7, .01, .002, 570.1, (640, 480), GREY),
    'avenue': solved(95.7, 71., 1.6, 4.026, -.054, -.041, 559.1, (640, 480), LOW),
    'corner': solved(-29.9, -37.4, .97, .316, .385, -.039, 1490., (1920, 1440), GREY),
    'foot': solved(-23.5, -32.5, 1.17, -.087, .172, -.02, 1490.4, (1920, 1440), GREY),
    'hill': solved(68.7, 75.3, 6.57, 3.764, .015, -.001, 1522.6, (1920, 1440), GREY),
    'door': E((-32., 12., 1.7), (-20., 2., 2.6), 70., (1500, 1000), GAME),
    'game': E((-60., -45., 1.7), (-10., -5., 7.), 62., (1500, 1000), GAME),
    'bus': E((68., -28., 1.7), (30., -48., 2.), 65., (1500, 1000), GAME),
    'stop': E((31., -80., 1.7), (13., -68., 1.6), 70., (1500, 1000), GAME),
    'bed': E((-46., -34., 1.7), (-20., -24., 2.), 70., (1500, 1000), GAME),
    'back': E((40., 60., 25.), (0., 0., 6.), 60., (1500, 1000), GAME),
    'top': E((5., -25., 150.), (5., -14., 0.), 48., (1500, 1200), GAME)}


def ground(plain):
    import bpy
    land = plain('land', (.12, .12, .11), .85)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -.12)); o = bpy.context.object; o.scale = (900, 900, 1); o.data.materials.append(land)


if __name__ == '__main__': view.main(V, ground)
