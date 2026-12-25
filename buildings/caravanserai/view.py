"""Pictures from the spots where the photographers stood, found by the solver, from the lane and the court.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import bpy
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
SOFT, SUN, SIDE, GAME = ((-.6, -.5, 50.), 1.2, (1, 1, 1), -.6), ((.35, -.55, 55.), 9., (1, .95, .87), -1.5), ((-.75, -.35, 40.), 9., (1, .95, .87), -1.5), ((-.5, -.75, 33.), 13., (1, .97, .93), -1.75)
def cut(cam, size, sun):
    """A solved camera: x, y, z, yaw, pitch, roll, focal length, and how far its middle lies off the middle of the picture."""
    x, y, z, yaw, p, r, f, ox, oy = cam; W, H = size; w, h = int(W + 2*abs(ox)), int(H + 2*abs(oy)); return ((x, y, z, yaw, p, r, f), (w, h), (int(abs(ox) - ox), int(abs(oy) - oy), W, H), sun)
V = {
    'straight': cut((1.948, -21.259, 1.587, .0984, -.0012, .0073, 2034, 0, 0), (1920, 1280), SIDE),            # photo of 2016 (Commons: Multanı karvansarayı.jpg)
    'portal': cut((2.894, -18.644, 1.764, .1085, .1500, -.0003, 1867, 0, 0), (1920, 1280), SOFT),               # Multani karvansarayı 2.JPG
    'left': cut((-1.315, -18.250, 1.967, .5174, .0357, .0271, 2452, 0, 0), (1920, 1440), SOFT),                  # Multani Carvansaray.jpg
    'lane': cut((-7.282, -19.518, 1.371, 1.1125, .0814, -.0050, 1857, 0, 0), (1920, 1319), SOFT),                # Baku Multani&Bukharacaravanserais 004
    'street': view.eye((-24., -42., 1.6), (0., -8., 2.4), 50, (1920, 1000), GAME), 'door': view.eye((2.2, -14.6, 1.6), (3.8, -8., 2.0), 62, (1700, 1300), GAME),
    'corner': view.eye((34., -24., 1.6), (18., -7., 2.2), 55, (1800, 1000), GAME), 'back': view.eye((-14., 34., 9.), (0., 6., 1.5), 62, (1900, 1000), ((.6, .7, 40.), 13., (1, .95, .88), -1.75)),
    'court': view.eye((-9.5, 5.6, 1.6), (6., 1.2, 1.8), 78, (1900, 1100), GAME), 'yard': view.eye((13., 4.6, 1.7), (15.2, .2, 1.9), 85, (1500, 1200), GAME), 'above': view.eye((-30., -34., 26.), (0., 0., 1.), 50, (1900, 1100), GAME)}

def ground(plain):
    """Dark grey setts, as in the lane."""
    a = plain('paving', (.13, .13, .125), .75); nt = a.node_tree; br = nt.nodes.new('ShaderNodeTexBrick'); tc = nt.nodes.new('ShaderNodeTexCoord'); br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = .20; br.inputs['Row Height'].default_value = .12; br.inputs['Mortar Size'].default_value = .010
    for i, c in ((1, (.16, .155, .15, 1)), (2, (.10, .10, .105, 1)), (3, (.05, .05, .048, 1))): br.inputs[i].default_value = c
    nt.links.new(tc.outputs['Object'], br.inputs['Vector']); nt.links.new(br.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, 0)); bpy.context.object.data.materials.append(a)

if __name__ == '__main__': view.main(V, ground)
