"""Pictures of the Aquatics Centre: the standing views, and the spots where two photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands seen from the model: 0 behind it, 90 to its right, 180 before the front."""
    a = np.radians(east); return ((np.sin(a), np.cos(a), high), strong, colour, ev)
GAME = sun(215, 33)
A = 174.623, -208.358, 13.02, -.659, .061, .015, 2962.89
B = 61.758, -148.412, 3.961, -.348, -.038, 0., 823.842
V = {
    'street': eye((35., -112., 1.6), (2., -40., 12.), 84, (1700, 850), GAME),
    'near': eye((-14., -92., 1.6), (4., -60., 6.5), 70, (1600, 1100), GAME),
    'corner': eye((128., -72., 1.6), (40., -10., 12.), 66, (1700, 900), GAME),
    'end': eye((150., 25., 1.6), (60., 0., 12.), 60, (1700, 850), sun(120, 33)),
    'back': eye((-60., 130., 1.6), (0., 40., 12.), 78, (1700, 850), sun(330, 33)),
    'above': eye((190., -190., 120.), (0., 0., 10.), 46, (1700, 1050), GAME),
    'under': eye((44., -61., 1.6), (62., -40., 4.2), 80, (1500, 1000), GAME),
    'door': eye((-8., -86., 1.6), (6., -52., 8.), 78, (1300, 1500), GAME),
    # as photographed; the sky of the first was grey
    'p_day': (A, (2000, 868), (0, 0, 2000, 868), ((.5, .5, 60), 1.5, (1, 1, 1), -1.0)),
    'p_dusk': (B, (1280, 854), (0, 0, 1280, 854), GAME),
}
def ground(plain):
    """A stand-in for the map: sand-coloured paving round the hall, asphalt, lawn."""
    import bpy
    def sheet(name, pts, z, col, rough): me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for p in pts], [], [tuple(range(len(pts)))]); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain(name, col, rough))
    sheet('far', [(-1500, -1500), (1500, -1500), (1500, 1500), (-1500, 1500)], -.09, (.12, .135, .085), .9); t = np.linspace(0, 2*np.pi, 73)[:-1]; sheet('paving', [(128*np.cos(a), 100*np.sin(a)) for a in t], -.02, (.35, .275, .175), .85); sheet('road', [(-900, -122), (900, -122), (900, -111), (-900, -111)], -.05, (.09, .09, .09), .85)
if __name__ == '__main__': view.main(V, ground)
