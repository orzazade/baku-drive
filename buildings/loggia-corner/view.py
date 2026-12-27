"""Pictures of the yellow stone house on Neftchilar avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-34., -52., 1.8), (-6., -20., 11.), 62., (1300, 1100), SUN), 'street': E((14., -46., 1.8), (-8., -23., 11.), 66., (1300, 1100), SUN), 'near': E((-4., -36., 1.7), (-12., -24., 11.), 88., (1100, 1200), SUN), 'above': E((-50., -70., 44.), (0., 0., 8.), 46., (1300, 1000), SUN), 'back': E((40., 40., 1.8), (0., 0., 11.), 62., (1200, 900), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('LoggiaCorner') or dict(at=[-563.2, -595.1, -24.3], turn=-43.9); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
