"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]     j2011 and w2018 for the halls, h_* for the stone house"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
GAME, NOON, WINTER, HOUSE = ((-.55, -.80, 33.), 12, (1, .97, .93), -1.75), ((.60, -.55, 60.), 13, (1, .97, .93), -1.45), ((.75, .10, 24.), 7, (1, .95, .88), -1.6), ((.8, -.35, 33.), 11, (1, .97, .93), -1.75)
E = view.eye
V = {
    'j2011': ((24.13, -40.38, 1.945, -.638, .04, .011, 2166.5), (1859, 1292), (640, 440, 900, 480), NOON),
    'w2018': ((-3.8, -77.6, .98, .307, .024, 0., 1155.), (1200, 822), (170, 320, 240, 160), WINTER),
    'door': E((1.6, -17.5, 1.65), (-.3, -6., 2.4), 62., (1500, 1100), GAME), 'inside': E((-1.2, -10.6, 1.7), (1.0, 2., .6), 78., (1500, 1000), GAME),
    'side': E((16., 5., 1.65), (0., 0., 2.2), 62., (1500, 900), GAME), 'left': E((-15., -14., 1.65), (0., 0., 2.4), 60., (1500, 950), GAME),
    'back': E((9., 24., 1.7), (0., 5., 1.6), 55., (1500, 950), GAME), 'top': E((-20., -32., 24.), (0., -3., 1.), 48., (1500, 1000), GAME), 'air': E((-26., -22., 1.7), (-14., -6., 3.4), 62., (1500, 1000), GAME),
    'h_street': E((-14., -62., 1.65), (0., -15., 4.2), 48., (1500, 900), HOUSE), 'h_door': E((4., -30., 1.65), (-.6, -19., 3.4), 66., (1500, 1000), HOUSE), 'h_corner': E((-42., -50., 1.65), (-4., -8., 4.), 46., (1500, 900), GAME),
    'h_north': E((-60., 14., 1.6), (-10., 0., 4.5), 44., (1500, 900), GAME), 'h_top': E((-38., -52., 34.), (0., 0., 4.), 48., (1500, 1000), GAME), 'h_back': E((38., 44., 1.7), (2., 6., 4.4), 52., (1500, 950), HOUSE)}


def ground(plain):
    import bpy
    land = plain('land', (.10, .12, .07), .9)                  # with a hole where the stair goes down
    for x0, x1, y0, y1 in ((-450, 450, -450, -9), (-450, 450, 9, 450), (-450, -3.2, -9, 9), (3.2, 450, -9, 9)): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, -.12)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(land)


if __name__ == '__main__': view.main(V, ground)
