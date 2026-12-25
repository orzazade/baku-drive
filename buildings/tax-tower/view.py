"""Test pictures of the tower; the last five stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <TaxTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(-.6, -.8, 33); BACK = sun(.7, .7, 35)
shot = lambda c, size, light: ((*c[:6], float(np.exp(c[6]))), size, (0, 0, *size), light)
V = {
    'street': eye((-62., -62., 1.6), (-10., 0., 62.), 78, (1100, 1500), GAME),
    'far': eye((-420., -330., 6.), (-12., 0., 80.), 24, (1100, 1300), GAME),
    'close': eye((-52., -34., 1.7), (-34., -8., 6.), 74, (1500, 1100), GAME),
    'door': eye((14., -36., 1.7), (6., -14., 6.), 74, (1500, 1100), GAME),
    'corner': eye((62., -58., 1.7), (0., 0., 40.), 74, (1100, 1500), GAME),
    'back': eye((-95., 80., 1.7), (-28., 6., 22.), 60, (1500, 1200), sun(-.8, .6, 33)),
    'above': eye((-90., -110., 110.), (-14., 0., 40.), 56, (1300, 1300), GAME),
    'gap': eye((-60., -70., 62.), (-8., -8., 50.), 26, (1500, 1100), GAME),
    # as photographed
    'dusk': shot((173.881, -136.530, 78.827, -.8816, .020, -.022, 6.931), (850, 1126), sun(-.5, -.8, 60, .5, (1, 1, 1), -.2)),
    'avenue': shot((-96.875, -72.785, 7.241, .9364, .437, -.055, 6.592), (804, 1020), sun(.75, .1, 40)),
    'drone': shot((-191.263, -126.561, 121.629, 1.1034, -.108, -.001, 6.753), (1340, 803), sun(-.7, -.5, 45)),
    'yard': shot((15.199, -61.582, 65.207, -.4336, -.699, -.013, 6.753), (1340, 788), sun(.8, .45, 40)),
    'flag': shot((-66.726, -26.549, 4.491, .7564, .272, .011, 6.890), (1800, 1350), sun(-.3, .6, 60, 1.5, (1, 1, 1), -.3)),
}


def ground(plain):
    """Grey paving, lawns, the avenue, and plain houses for the glass to mirror."""
    import bpy
    def flat(name, x0, y0, x1, y1, z, m): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(m)
    road, pave, lawn = plain('road', (.055, .055, .06), .8), plain('pave', (.36, .355, .34), .8), plain('lawn', (.07, .13, .03), .95); flat('g', -3000, -3000, 3000, 3000, -.10, plain('earth', (.20, .18, .13), .95)); flat('p', -75, -46, 27, 30, -.03, pave); flat('r', -900, -110, 900, -56, -.05, road); flat('l', -140, -50, -76, 10, -.04, lawn); flat('d', -75, -30, 48, -24, -.02, road)
    r = np.random.default_rng(3); M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .40, .32), (.55, .52, .46), (.30, .30, .32), (.60, .60, .60)))]
    for _ in range(420):
        a, d = r.uniform(0, 2*np.pi), r.uniform(130, 1500); x, y = d*np.cos(a), d*np.sin(a)
        if abs(y + 83) < 45 or np.hypot(x + 97, y + 73) < 60 or (d < 520 and x < -40 and y < -40) or (d < 320 and x*y < 0 and x > 0): continue
        h = r.choice([6, 9, 12, 18, 40], p=[.35, .3, .2, .1, .05]); bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h/2 - 1)); o = bpy.context.object; o.scale = (r.uniform(14, 40), r.uniform(12, 26), h); o.rotation_euler = (0, 0, r.uniform(0, 3)); o.data.materials.append(M[r.integers(4)])


if __name__ == '__main__': view.main(V, ground)
