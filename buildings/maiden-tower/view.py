"""Pictures of the tower: five standing views, and the spots where four photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
def sun(turn, high, strong=13., colour=(1, .96, .89), ev=-1.75):
    """turn: degrees against the clock from the spur, where the sun stands."""
    a = np.radians(turn); return ((np.cos(a), np.sin(a), high), strong, colour, ev)
GAME, SOFT = sun(-115, 33), sun(-60, 55, 4., (1, .97, .92), -.45)
V = {
    'street': eye((-20., -34., 1.6), (4., 0., 12.5), 60, (1100, 1500), GAME),
    'door': eye((-13.5, -9.5, 1.6), (-6.5, -3.6, 3.3), 60, (1600, 1100), GAME),
    'sea': eye((30., -44., .5), (8., 0., 12.), 52, (1500, 1200), GAME),
    'spur': eye((48., -3., .5), (12., 1., 12.), 50, (1100, 1500), GAME),
    'above': eye((36., -52., 62.), (8., 1., 12.), 36, (1200, 1500), GAME),
    'back': eye((36., 17., -.8), (10., 3., 11.), 62, (1200, 1500), sun(60, 40)),
    'ribs': eye((-14., -20., 1.6), (-5.2, -5.6, 14.7), 26, (1600, 1200), GAME),
    # as photographed: x, y, z, yaw, pitch, roll, focal length; the frame is made larger where the photograph was cropped off centre
    'p229': ((-19.449, -15.013, 1.786, .903, .513, .013, 1317.), (1280, 1920), (0, 0, 1280, 1920), SOFT),
    'p209': ((75.1, -20.63, 1.21, -1.243, .192, -.011, 2204.), (1280, 1011), (0, 0, 1280, 1011), sun(-120, 45)),
    'p230': ((55.96, -2.91, 1.89, -1.559, .173, .008, 2122.), (1758, 2774), (478, 0, 1280, 2047), SOFT),
    'p215': ((41.64, 17.97, -2.18, -2.13, .353, .017, 1494.), (1280, 1707), (0, 0, 1280, 1707), sun(45, 40, 9.)),
}
def ground(plain):
    """A stand-in for the map: pale paving at the door, falling to the sea and to the lane behind."""
    import bpy
    n = 121; x, y = np.meshgrid(np.linspace(-150, 150, n), np.linspace(-150, 150, n)); z = -(1.3 + 2.5*np.clip((y + 2)/14, 0, 1))*np.clip((x - 4)/18, 0, 1) - .02; me = bpy.data.meshes.new('ground'); i = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel()
    me.from_pydata(np.stack([x, y, z], 2).reshape(-1, 3).tolist(), [], np.stack([i, i + 1, i + n + 1, i + n], 1).tolist()); ob = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain('paving', (.36, .32, .26), .85))
if __name__ == '__main__': view.main(V, ground)
