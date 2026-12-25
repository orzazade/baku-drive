"""Pictures of the terminal: the standing views, and the spots where the photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands seen from the model: 0 behind it, 90 to its right, 180 before the front."""
    a = np.radians(east); return ((np.sin(a), np.cos(a), high), strong, colour, ev)
GAME, GREY = sun(222, 33), sun(150, 50, 3., (1, .98, .95), -.35)
def spot(x, y, z, yaw, pitch, roll, f, W, H, s): return ((x, y, z, yaw, pitch, roll, f), (W, H), (0, 0, W, H), s)
def part(x, y, z, yaw, pitch, roll, f, W, H, cut, s): return ((x, y, z, yaw, pitch, roll, f), (W, H), cut, s)
A = (-1537.09, -1098.52, 302.73, .9990, -.1888, -.0038, 13894.9)
V = {
    'street': eye((-26., -124., 1.6), (16., -70., 8.), 72, (1700, 1000), GAME),
    'door': eye((-18., -100., 1.6), (8., -72., 4.5), 66, (1600, 1050), GAME),
    'corner': eye((-150., -128., 1.6), (-90., -60., 9.), 62, (1700, 950), GAME),
    'back': eye((-150., 4., 1.6), (-60., 42., 12.), 62, (1700, 950), sun(280, 33)),
    'above': eye((-240., -260., 170.), (4., 6., 8.), 46, (1700, 1050), GAME),
    'wing': eye((36., -112., 1.6), (92., -72., 8.), 66, (1700, 1000), GAME),
    'near': eye((-14., -84., 1.6), (-28., -66., 12.), 62, (1500, 1100), GAME),
    'mouth': eye((56., -99., 1.6), (55., -78., 3.), 62, (1500, 1100), GAME),
    'bus': eye((24., -93., 1.6), (34., -80., 1.9), 56, (1500, 1100), GAME),
    'bed': eye((-24., -96., 1.6), (-12., -87., .6), 50, (1500, 1000), GAME),
    'sign': eye((-78., -112., 1.6), (-88., -97., 3.2), 50, (1300, 1000), GAME),
    'tip': eye((-160., -96., 1.6), (-136., -74., 9.), 70, (1300, 1300), GAME),
    'pier': eye((-150., 60., 1.6), (-90., 60., 8.), 62, (1600, 900), sun(280, 33)),
    'lights': eye((-60., -90., 75.), (-8., -6., 33.), 42, (1600, 1000), GAME),
    # as photographed
    'air': part(*A, 4535, 3023, (700, 780, 2000, 640), sun(300, 12, 5., (1, .94, .86), -.9)),
    'p_bus': spot(24.60, -87.30, 1.50, 1.3030, .2664, -.0703, 1319.6, 1920, 1440, sun(262, 20)),
    'p_taxi': spot(3.93, -112.48, 1.44, .9795, -.0166, .0067, 4018.2, 1920, 1440, sun(240, 38)),
}
def ground(plain):
    """A stand-in for the map: asphalt, a lighter apron behind, lawns."""
    import bpy
    def sheet(name, pts, z, col, rough): me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for p in pts], [], [tuple(range(len(pts)))]); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain(name, col, rough))
    sheet('asphalt', [(-900, -900), (900, -900), (900, 900), (-900, 900)], -.08, (.085, .085, .088), .85); sheet('apron', [(-900, -60), (900, -60), (900, 900), (-900, 900)], -.05, (.13, .13, .13), .85)
    sheet('lawn1', [(-101, -85.2), (-66.5, -84.3), (-66.7, -101.9), (-83, -106), (-101, -117), (-112, -134)], .02, (.05, .09, .025), .95); sheet('lawn2', [(86.7, -80.5), (113, -83), (126, -96), (131, -124), (109, -104), (84.5, -98.8)], .02, (.05, .09, .025), .95)
    for y in (-108, -111, -114, -121, -124, -127): sheet(f'zebra{y}', [(-37, y), (-29, y), (-29, y + 1), (-37, y + 1)], -.06, (.6, .6, .58), .7)
if __name__ == '__main__': view.main(V, ground)
