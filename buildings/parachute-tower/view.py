"""Pictures of the Parachute Tower. `p19` and `n16` stand where two of the photographers stood (solved, README.md), so a picture can lie beside its photograph.
blender -b -t 5 --factory-startup -P view.py -- <ParachuteTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, bpy
from view import eye
TURN = -23.
def sun(compass, high, strong=12., colour=(1, .98, .95), ev=-1.75):
    a = radians(compass - TURN); return ((sin(a), cos(a), high), strong, colour, ev)
GAME, DULL = sun(238, 33), sun(200, 45, .8, (1, 1, 1), -1.0)
def shot(at, size, rx, ry, f, cut=None, light=GAME): return ((*at, *rx, f), size, cut or (0, 0, *size), light)
V = {'street': eye((26., -31., 1.0), (0., 0., 30.), 62, (1100, 1700), GAME), 'far': eye((-78., -70., 1.0), (0., 0., 34.), 46, (1100, 1700), GAME), 'door': eye((9.5, -8.5, 1.65), (2.4, -1.8, 3.4), 62, (1500, 1050), GAME), 'foot': eye((13., -12.5, 1.65), (0., 0., 8.6), 60, (1100, 1500), GAME),
     'clock': eye((31., -37., 30.), (0., 0., 46.4), 24, (1600, 1100), GAME), 'under': eye((9., -13., 1.65), (0., 0., 40.), 46, (1200, 1500), GAME), 'back': eye((24., 33., 1.0), (0., 0., 30.), 62, (1100, 1700), GAME), 'above': eye((60., -52., 98.), (0., 0., 44.), 40, (1100, 1500), GAME), 'top': eye((22., -26., 60.), (0., 0., 67.), 30, (1100, 1300), GAME)}


def solved():
    """The two cameras found by the solver, moved to z = 0 on the terrace."""
    def cam(a, d, z, yaw, pit, rol, f, size, light): a = radians(a); x, y = d*sin(a), -d*cos(a); return ((x, y, z, np.arctan2(-x, -y) + yaw, pit, rol, f), size, (0, 0, *size), light)
    return {'p19': cam(48.379, 118.602, 1.0, -.001, .267, -.008, 8873.6, (3848, 5720), DULL), 'n16': cam(-53.01, 51.771, 4.27, .047, .442, -.024, 3197.4, (3120, 4160), DULL), 'p10': cam(47.262, 97.182, 1.0, -.043, .284, .010, 4737.3, (2592, 3888), sun(215, 62, 12.))}
V.update(solved())
CUT = {'clock19': ('p19', (1420, 1560, 1020, 800)), 'foot19': ('p19', (1480, 4300, 920, 1100)), 'mid19': ('p19', (1560, 3000, 780, 1100)), 'top19': ('p19', (1600, 200, 620, 1300))}
for k, (p, c) in CUT.items(): V[k] = (V[p][0], V[p][1], c, V[p][3])


def square(plain):
    pave = plain('pave', (.36, .35, .33), .8); park = plain('park', (.06, .085, .03), .95)
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.6)); bpy.context.object.data.materials.append(pave)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -.35)); o = bpy.context.object; o.scale = (34, 22, .7); o.data.materials.append(pave)
    r = np.random.default_rng(4)
    for i in range(60): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r.uniform(3, 5.5), location=(r.uniform(-150, 150), r.uniform(45, 95), 3.)); bpy.context.object.data.materials.append(park)


if __name__ == '__main__': view.main(V, square)
