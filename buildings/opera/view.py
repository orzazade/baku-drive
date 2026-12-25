"""Pictures from the spots where the photographers stood, found by the solver, and from the street.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import bpy
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
MORNING, LEFT, NOON, GAME, DULL = ((-.72, -.62, 38.), 13., (1, .95, .87), -1.75), ((-.80, -.45, 30.), 13., (1, .94, .85), -1.75), ((-.35, -.70, 48.), 13., (1, .95, .88), -1.75), ((-.5, -.75, 33.), 13., (1, .97, .93), -1.75), ((-.6, -.5, 50.), 1.2, (1, 1, 1), -.75)
def cut(cam, size, sun):
    """A solved camera: x, y, z, yaw, pitch, roll, focal length, and how far its middle lies off the middle of the picture."""
    x, y, z, yaw, p, r, f, ox, oy = cam; W, H = size; w, h = int(W + 2*abs(ox)), int(H + 2*abs(oy)); return ((x, y, z, yaw, p, r, f), (w, h), (int(abs(ox) - ox), int(abs(oy) - oy), W, H), sun)
V = {
    'left': cut((-26.6589, -50.1969, 1.3434, .6679, .3250, .0222, 1670.5, -5.2, 1.7), (1920, 1440), LEFT),                    # photo 016
    'right': cut((17.4229, -45.5211, 1.3397, -.5728, .3592, .0348, 1450.5, 10.1, 11.8), (1920, 1440), LEFT),                 # photo 015
    'corner': cut((-17.2389, -48.8318, 1.8071, .5224, .3674, -.0100, 1605.1, 34.2, -19.1), (1920, 1347), MORNING),           # photo 007
    'towers': cut((1.4045, -45.4191, 1.4967, -.0101, .6116, -.0042, 2561.2, -19.5, 73.1), (1920, 1919), NOON),              # photo 004
    'ramp': cut((-22.807, -37.095, 1.632, .987, .039, .013, 1321.5, 4.2, 346.1), (1920, 1280), DULL),                       # photo 009
    'street': view.eye((4., -66., 1.6), (1., -26., 9.), 62, (1920, 1200), GAME), 'door': view.eye((-2., -41., 1.6), (1.2, -27., 4.6), 72, (1800, 1300), GAME),
    'side': view.eye((-33., -33., 1.6), (-17., -20., 8.), 70, (1500, 1400), LEFT), 'back': view.eye((46., 62., 26.), (2., 6., 9.), 48, (1900, 1200), ((.6, .7, 40.), 13., (1, .95, .88), -1.75)), 'above': view.eye((-52., -74., 46.), (0., 0., 7.), 44, (1900, 1300), GAME),
    'mask': view.eye((-19., -39., 1.7), (-14.2, -26., 12.3), 30, (1400, 1400), LEFT), 'tower': view.eye((-13., -48., 1.7), (-5.2, -26., 17.), 34, (1300, 1700), LEFT)}

def ground(plain):
    """Grey-pink paving in large slabs, as in the street today."""
    a = plain('paving', (.36, .315, .29), .75); nt = a.node_tree; br = nt.nodes.new('ShaderNodeTexBrick'); tc = nt.nodes.new('ShaderNodeTexCoord'); br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = .9; br.inputs['Row Height'].default_value = .6; br.inputs['Mortar Size'].default_value = .006
    for i, c in ((1, (.38, .33, .305, 1)), (2, (.33, .29, .27, 1)), (3, (.20, .18, .17, 1))): br.inputs[i].default_value = c
    nt.links.new(tc.outputs['Object'], br.inputs['Vector']); nt.links.new(br.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, 0)); bpy.context.object.data.materials.append(a)

if __name__ == '__main__': view.main(V, ground)
