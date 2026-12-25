"""Pictures of the convention centre from the spots where six photographers stood (found by a solver, README.md), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
GAME, HAZE, REAR = ((.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((-.25, -.95, 60.), 2.2, (1, .98, .95), -.45), ((.75, -.6, 38.), 5.2, (1, .96, .90), -.75)
def solved(c, size, cut, sun): return tuple(c), size, cut, sun
def mine(a, b, wide, size=(1800, 1200), sun=GAME): return eye(a, b, wide, size, sun)
V = {
    'road': solved([93.8575, -94.9546, 2.0945, -0.8529, -0.0334, -0.008, 975.2745], (2048, 1961), (0, 0, 2048, 1365), GAME),
    'near': solved([83.7018, -96.3992, 1.4255, -1.0216, 0.3406, 0.014, 1441.5876], (2048, 1379), (0, 14, 2048, 1365), GAME),
    'evening': solved([-38.562, -121.611, 2.2717, 0.3749, -0.0115, 0.0023, 984.5766], (2048, 2127), (0, 0, 2048, 1365), GAME),
    'tower': solved([-3.0218, -438.4025, 58.0339, 0.0436, -0.1122, 0.0013, 2307.267], (1280, 2276), (100, 900, 860, 420), HAZE),
    'left': solved([-83.5511, -74.3566, 2.0855, 0.5289, 0.2588, -0.0254, 2188.9538], (2048, 1365), (0, 0, 2048, 1365), GAME),
    'lawn': solved([-30.5878, 174.4075, 16.7811, 2.9327, -0.1166, -0.025, 568.2737], (800, 533), (0, 0, 800, 533), REAR),
    'street': mine((62., -104., 1.6), (6., -66., 10.), 84), 'door': mine((-9., -100., 1.6), (-8., -74., 5.), 84), 'hall': mine((14., -88., 1.6), (2., -70., 4.), 76), 'corner': mine((88., -46., 3.2), (50., -20., 10.), 80),
    'driver': mine((98., 6., 3.6), (56., 24., 12.), 84), 'west': mine((-110., -40., 1.8), (-50., -10., 12.), 84), 'back': mine((44., 150., 9.2), (4., 90., 14.), 80, sun=REAR), 'backdoor': mine((16., 118., 9.1), (4., 92., 11.), 74, sun=REAR),
    'gap': mine((66., -92., 34.), (33., -58., 21.), 46), 'gap2': mine((-84., -84., 36.), (-45., -56., 20.), 46), 'bay': mine((84., -22., 9.5), (50., -14., 9.), 70),
    'above': mine((-150., -190., 130.), (0., 0., 10.), 50), 'top': mine((170., 190., 120.), (0., 0., 10.), 50)}


def ground(plain):
    """Pale paving in front, dark road round it, and the paving that is one storey higher at the back."""
    import bpy
    for name, col, w, d, x, y, z in (('road', (.09, .09, .095), 1600, 1600, 0, 0, -.30), ('paving', (.50, .48, .44), 150, 95, -14, -74, -.04), ('upper', (.12, .17, .05), 260, 120, 0, 164.5, 7.40)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, d, 1); o.data.materials.append(plain(name, col, .8))


if __name__ == '__main__': view.main(V, ground)
