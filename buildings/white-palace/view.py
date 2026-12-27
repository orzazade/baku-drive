"""Pictures of the white palace house. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-34., -76., 1.8), (-2., -34., 17.), 72., (1300, 1200), GAME), 'front': E((-22., -66., 1.8), (-19., -34., 17.), 78., (1200, 1300), GAME), 'near': E((-12., -52., 1.8), (-4., -35., 13.), 74., (1300, 1200), GAME), 'top': E((-4., -78., 30.), (-10., -34., 28.), 42., (1300, 1100), GAME), 'above': E((82., -96., 84.), (0., 0., 8.), 56., (1300, 1100), GAME), 'back': E((-78., 70., 1.8), (-6., 6., 16.), 66., (1200, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('WhitePalace') or dict(at=[-1635.6, 1931.2, 62.7], turn=-102.8); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
