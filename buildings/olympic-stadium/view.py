"""Pictures of the stadium: the standing views, and the spots where the photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands seen from the model: 0 behind it, 90 to its right, 180 before the front."""
    a = np.radians(east); return ((np.sin(a), np.cos(a), high), strong, colour, ev)
GAME = sun(232, 33)
A = (-252.3526, -431.7388, 6.734, 0.51495, 0.1539, -0.0027, 2264.2912); B = (174.0725, 923.2221, 267.0339, 3.29655, -0.2558, -0.0138, 2233.6239)
V = {
    'street': eye((-60., -560., 4.), (0., -140., 26.), 46, (1700, 800), GAME),
    'near': eye((40., -215., 1.6), (0., -150., 16.), 74, (1700, 1000), GAME),
    'door': eye((14., -160., 8.9), (-3., -135., 12.), 72, (1600, 1050), GAME),
    'corner': eye((-230., 150., 1.6), (-120., 60., 22.), 66, (1700, 950), sun(300, 33)),
    'ramp': eye((8., 348., 1.8), (0., 150., 20.), 52, (1700, 950), sun(300, 33)),
    'above': eye((-300., -330., 210.), (0., 0., 14.), 48, (1700, 1050), GAME),
    'bowl': eye((0., -250., 150.), (0., 20., 6.), 44, (1700, 1050), GAME),
    'far': eye((-520., -900., 5.), (0., 0., 24.), 26, (1700, 700), GAME),
    # as photographed
    'p_ramp': (A, (2560, 1920), (560, 960, 1520, 620), sun(150, 48, 11., (1, .97, .93), -1.75)),
    'p_air': (B, (1160, 774), (0, 200, 1160, 574), sun(205, 22, 10., (1, .95, .88), -1.7)),
}
def ground(plain):
    """A stand-in for the map: pale paving on all sides, lawns beyond."""
    import bpy
    def sheet(name, pts, z, col, rough): me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for p in pts], [], [tuple(range(len(pts)))]); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain(name, col, rough))
    a = np.linspace(0, 2*np.pi, 72, endpoint=False); sheet('far', [(-2500, -2500), (2500, -2500), (2500, 2500), (-2500, 2500)], -.09, (.13, .125, .10), .9); sheet('paving', np.column_stack([360*np.cos(a), 360*np.sin(a)]).tolist(), -.02, (.27, .26, .245), .85)
if __name__ == '__main__': view.main(V, ground)
