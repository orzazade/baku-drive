"""Pictures of the palace from fixed eyes, and from the spots where photographers stood (README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
from levels import land
def sun(turn, high, strong=13., colour=(1, .96, .89), ev=-1.75):
    """turn: degrees against the clock from the east, where the sun stands."""
    a = np.radians(turn); return ((np.cos(a), np.sin(a), high), strong, colour, ev)
GAME = sun(-125, 33)
V = {
    # the five of every round
    'street': eye((66, -40, 0.4), (50, -8, 3.5), 62, (1600, 1000), sun(-40, 33)),
    'door': eye((63, -19.4, .1), (54.5, -17.5, 3.2), 62, (1100, 1300), sun(-35, 40)),
    'corner': eye((-50, 26, -2.6), (-24, 4, -1.5), 62, (1600, 1000), GAME),
    'back': eye((-78, -10, -.4), (0, -4, 1.5), 52, (1600, 1100), GAME),
    'above': eye((-70, -62, 62), (2, 0, -4), 50, (1600, 1100), GAME),
    'above2': eye((62, 58, 50), (4, 0, 0), 52, (1600, 1100), sun(20, 40)),
    # beside photographs
    'west': ((-77.92, -9.27, -1.55, 1.527, -.055, 0., 1377.), (1280, 879), (0, 0, 1280, 879), sun(-140, 40)),
    'northlane': eye((-14.4, 18.2, 3.4), (-26.5, 3.0, -2.8), 72, (1280, 877), sun(150, 14, 9.)),
    'tombdoor': eye((-16., -2.6, LOW := -4.6), (-24.8, .7, -2.0), 58, (900, 1350), sun(80, 40)),
    'southcourt': eye((17., -39.8, -.8), (18.5, -22, 2.9), 76, (1280, 809), sun(-60, 45)),
    'eastgarden': eye((46.4, -30.4, .0), (28, -14, 3.5), 66, (1280, 853), sun(-60, 45)),
    'north': eye((24., 52, 4.2), (25.5, 16.4, 7.6), 60, (1280, 853), sun(-100, 55)),
    'front': eye((-6.5, .5, 1.6), (9, -.6, 5.2), 74, (1280, 859), sun(-170, 25)),
    'maus': eye((27, -21.5, 1.5), (28, -34, .6), 66, (1280, 853), sun(-60, 45)),
    'divportal': eye((-6, 20.9, 5.), (1, 20.9, 6.), 62, (800, 1200), sun(-160, 30)),
    'divan': eye((1.2, 34.6, 1.7), (7.5, 24, 3.2), 82, (1280, 1000), sun(120, 30)),
    'divan2': eye((-32, 40, 14), (6, 24, 2), 50, (1400, 900), sun(170, 35)),
    'tomb': eye((-60, -10, -1.), (-31, -.7, -1), 40, (1500, 1100), GAME),
    'minaret': eye((-30, -18, 9.), (-13, -10, 9.8), 26, (900, 1500), GAME),
}
def ground(plain):
    import bpy
    n = 701; q = np.linspace(-1, 1, n); q = 90*q + 160*q**5; X, Y = np.meshgrid(q, q); Z = land(X.ravel(), Y.ravel()); me = bpy.data.meshes.new('land'); i = np.arange(n*n).reshape(n, n)
    me.from_pydata(np.stack([X.ravel(), Y.ravel(), Z], 1).tolist(), [], np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], 2).reshape(-1, 4).tolist()); o = bpy.data.objects.new('land', me); bpy.context.scene.collection.objects.link(o); me.materials.append(plain('paving', (.30, .28, .25), .85))
if __name__ == '__main__': view.main(V, ground)
