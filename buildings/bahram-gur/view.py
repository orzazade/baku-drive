"""Pictures from about the spots where the photographers stood, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
GAME, FRONT, HAZE = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((-.7, .5, 35.), 7., (1, .97, .93), -1.35), ((-.8, .5, 30.), 3., (1, .97, .94), -.9)
E = view.eye
V = {'front': E((-.15, -4.9, 1.5), (-.02, -.6, 1.62), 58., (1100, 1250), FRONT), 'side': E((-8.2, -1.6, 1.5), (0., -.2, 2.3), 50., (1100, 1300), HAZE), 'other': E((8.6, 2.2, .75), (.0, -.1, 2.0), 50., (1300, 1000), GAME), 'back': E((2.5, 8., 1.6), (0, 0, 2.4), 45., (1000, 1100), GAME),
    'square': E((-11., -13., 1.7), (0., 0., 1.6), 50., (1500, 950), GAME), 'head': E((-.9, -3.2, 3.2), (.05, -.3, 3.85), 32., (1000, 1000), GAME), 'beast': E((-2.6, -3.4, 2.4), (-.2, -1.0, 2.1), 42., (1100, 1000), GAME), 'above': E((-9., -16., 13.), (0., 0., .5), 50., (1500, 950), GAME)}
def ground(plain):
    import bpy
    from math import cos, sin, tau
    n = 96; P = [(r*cos(i*tau/n), r*sin(i*tau/n), 0) for r in (8.39, 600.) for i in range(n)]; me = bpy.data.meshes.new('g'); me.from_pydata(P, [], [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o); me.materials.append(plain('paving', (.34, .335, .31), .8))
if __name__ == '__main__': view.main(V, ground)
