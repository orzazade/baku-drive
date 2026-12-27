"""Pictures of the wedding palace beside Moscow avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((-26., -52., 7.), (-1., -12., 8.), 40., (1300, 1000), SUN), 'front': E((1., -40., 1.8), (0., -15., 8.), 46., (1300, 1000), SUN), 'near': E((-6., -28., 1.7), (0., -15., 6.5), 76., (1200, 1000), SUN), 'above': E((-34., -40., 34.), (0., 0., 6.), 48., (1300, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('WeddingPalace') or dict(at=[-3078.0, 3912.5, 115.7], turn=-114.6); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
