"""Pictures of the arena: the standing views, and the spot where the photographer of the front stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape as sh
from view import eye
def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands seen from the model: 0 behind it, 90 to its right, 180 before the front."""
    a = np.radians(east); return ((np.sin(a), np.cos(a), high), strong, colour, ev)
GAME = sun(232, 33)
q = lambda u, v, z: (*sh.place((u, v)).tolist(), z)
A = (*q(3.45534, -123.63039, 1.51171), -.01170 - np.radians(sh.TURN), .34324, .00738, 444.27962)
V = {
    'street': eye((-20., -290., 3.), (-4., -40., 9.), 34, (1700, 700), GAME),
    'near': eye(q(34., -118., 1.6), q(14., -76., 9.), 74, (1700, 1000), GAME),
    'corner': eye(q(95., -70., 1.6), q(30., 0., 9.), 66, (1700, 950), GAME),
    'side': eye(q(140., 40., 2.), q(30., 24., 8.), 56, (1700, 800), sun(120, 33)),
    'left': eye(q(-120., -10., 2.), q(-20., 14., 8.), 66, (1700, 850), sun(260, 33)),
    'back': eye(q(-70., 165., 4.), q(0., 60., 8.), 56, (1700, 850), sun(330, 33)),
    'above': eye(q(-110., -190., 95.), q(0., -6., 6.), 44, (1700, 1050), GAME),
    'far': eye((160., -400., 4.), (0., -20., 10.), 26, (1700, 620), GAME),
    'door': eye(q(-3., -98.5, 3.2), q(-3., -78., 8.), 76, (1600, 1050), GAME),
    # as photographed
    'p_front': (A, (900, 530), (0, 0, 900, 530), sun(118, 52, 11., (1, .97, .93), -1.85)),
}
def ground(plain):
    """A stand-in for the map: pale paving round the house, the road, lawns beyond."""
    import bpy
    def sheet(name, pts, z, col, rough): me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for p in pts], [], [tuple(range(len(pts)))]); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain(name, col, rough))
    sheet('far', [(-1500, -1500), (1500, -1500), (1500, 1500), (-1500, 1500)], -.09, (.12, .135, .085), .9); sheet('paving', [(-100, -108), (100, -108), (100, 130), (-100, 130)], -.02, (.40, .38, .345), .85); sheet('road', [(-900, -185), (900, -185), (900, -108.3), (-900, -108.3)], -.05, (.20, .195, .185), .85)
if __name__ == '__main__': view.main(V, ground)
