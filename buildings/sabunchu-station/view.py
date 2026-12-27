"""Pictures of the station from fixed eyes, and from the spots where photographers stood (README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
def sun(turn, high, strong=13., colour=(1, .97, .92), ev=-1.75):
    """turn: degrees against the clock from the right of the front, where the sun stands."""
    a = np.radians(turn); return ((np.cos(a), np.sin(a), high), strong, colour, ev)
GAME = sun(-115, 33); GREY = sun(-90, 60, 5., (1, 1, 1), -1.4)
V = {
    # the five of every round
    'street': eye((-14, -50, 1.6), (-20, -8, 8.2), 76, (1600, 900), GAME),
    'door': eye((-15, -26, 1.6), (-8.5, -11, 6.4), 72, (1300, 1300), GAME),
    'corner': eye((-84, -42, 1.6), (-46, 0, 8.6), 62, (1600, 1000), sun(-130, 33)),
    'back': eye((-95, 26, 1.6), (-52, 19, 8.), 62, (1600, 1000), sun(165, 33)),
    'above': eye((-86, -62, 52), (-20, 3, 5), 58, (1600, 1000), GAME),
    # beside photographs
    'p005': ((-85.347, -85.182, -.02, .48, .04, .0039, 2218.6), (2464, 1920), (544, 0, 1920, 1228), sun(-120, 45)),
    'p020': ((-9.147, -38.322, 1.157, -.0245, .2905, -.0002, 1216.2), (1942, 1304), (22, 24, 1920, 1280), GREY),
    'p019': ((-97.048, -45.453, 14.367, .8772, .0092, -.0036, 1801.6), (2126, 1360), (206, 0, 1920, 1344), sun(-120, 45)),
    'p017': ((-96.64, -50.826, 15.388, .6925, .0181, .0035, 4568.7), (1950, 2570), (30, 10, 1920, 2560), sun(-120, 40)),
    'gatewest': eye((-72, 22, 1.8), (-53, 20.6, 10.), 66, (1200, 1500), sun(-160, 33)),
    'gatedoor': eye((-56.3, 20.6, 5.9), (-50.4, 20.6, 10.4), 96, (900, 1200), sun(-160, 33)),
    'shops': eye((-46, -21, 1.3), (-38, -7, 3.4), 70, (1600, 1000), GAME),
    'near': eye((-44.5, -15, 1.6), (-41, -7, 7.), 62, (1300, 1300), GAME),
    'shade': eye((-70, 14, 1.3), (-52, 6, 6.), 62, (1600, 1100), sun(-60, 33)),
    'yard': eye((60, 70, 45), (-20, 10, 4), 56, (1600, 1000), sun(60, 40)),
    'capital': eye((-20, -21, 3.), (-20.3, -8.7, 8.5), 62, (1400, 1300), GAME),
    'towerhead': eye((-70, -32, 14), (-49, -4, 26), 34, (1000, 1300), GAME),
}
def ground(plain):
    """The street climbs to the back, about 2.7 cm on every metre (README.md)."""
    import bpy
    paving = plain('paving', (.085, .085, .088), .8); bpy.ops.mesh.primitive_plane_add(size=900, location=(-52, -7, 0)); o = bpy.context.object; o.rotation_euler = (np.arctan(.027), np.arctan(.003), 0); o.data.materials.append(paving)
if __name__ == '__main__': view.main(V, ground)
