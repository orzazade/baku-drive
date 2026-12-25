"""Test pictures of the bank; the last five stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <CentralBank.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(-.6, -.8, 33); GREY = sun(-.3, -.6, 60, .6, (1, 1, 1), -.2); LEFT = sun(-.9, -.5, 40); RIGHT = sun(.8, .3, 45); LATE = sun(-.7, -.7, 6, 1.2, (1, .7, .45), .1); BACK = sun(.9, .5, 30, 3.5)
shot = lambda c, size, light: ((c[0], c[1], c[2] + 3.23, *c[3:6], float(np.exp(c[6]))), size, (0, 0, *size), light)          # the solved heights start at eye height, 3.23 m lower
V = {
    'street': eye((-34., -62., 1.6), (0., -10., 22.), 66, (1100, 1400), GAME),
    'door': eye((-7., -45., 1.7), (0., -22., 4.4), 62, (1500, 1100), GAME),
    'corner': eye((58., -52., 1.7), (4., -8., 22.), 60, (1100, 1400), GAME),
    'back': eye((-52., 62., 1.7), (0., 0., 20.), 58, (1400, 1300), sun(-.8, .6, 33)),
    'above': eye((-48., -72., 78.), (0., -6., 26.), 46, (1500, 1200), GAME),
    'far': eye((-190., -240., 6.), (0., 0., 26.), 17, (1200, 1000), GAME),
    'dusk': shot((13.8042, -166.2353, -1.2959, -.0995, .1336, -.0130, 8.5109), (1728, 2304), LATE),
    'park': shot((-29.3773, -212.9814, -.8594, .2791, -.0319, -.0217, 7.5469), (1920, 1440), LEFT),
    'side': shot((157.6110, 18.4811, 1.1980, 4.5550, .1883, -.0088, 8.7962), (1920, 2560), RIGHT),
    'rear': shot((20.0264, 239.8631, .0216, 3.2773, .0310, -.0226, 7.6340), (1920, 1440), BACK),
    'flowers': shot((-11.6531, -275.0852, -1.0300, .0741, .0075, -.0076, 7.7233), (1920, 1440), GREY),
}


def ground(plain):
    """Paving, the street, the park, and plain houses for the glass to mirror."""
    import bpy
    def flat(x0, y0, x1, y1, z, m): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(m)
    road, lawn = plain('road', (.10, .10, .102), .8), plain('lawn', (.06, .11, .03), .95); flat(-3000, -3000, 3000, 3000, -.10, plain('earth', (.22, .21, .18), .95)); flat(-60, -50, 60, 60, -.03, plain('court', (.20, .19, .18), .7)); flat(-900, -66, 900, -51, -.05, road); flat(-60, -300, 45, -72, -.04, plain('park', (.42, .38, .35), .35)); flat(-48, -46, -14, -36, -.01, lawn); flat(14, -46, 48, -36, -.01, lawn)
    r = np.random.default_rng(3); M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .40, .32), (.55, .52, .46), (.30, .30, .32), (.60, .60, .60)))]
    for _ in range(420):
        a, d = r.uniform(0, 2*np.pi), r.uniform(95, 1200); x, y = d*np.cos(a), d*np.sin(a)
        if -75 < x < 70 and y < 0 or abs(y + 58) < 22 or (abs(x - 100) < 70 and abs(y - 15) < 22) or (abs(x - 15) < 60 and y > 0 and y < 260): continue
        h = r.choice([12, 16, 18, 24, 45], p=[.3, .3, .2, .15, .05]); bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h/2)); o = bpy.context.object; o.scale = (r.uniform(14, 34), r.uniform(12, 26), h); o.rotation_euler[2] = r.uniform(0, 3); o.data.materials.append(M[r.integers(0, 4)])


if __name__ == '__main__': view.main(V, ground)
