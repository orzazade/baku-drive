"""Pictures of the house with the hollow corner. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'corner': E((-58., -26., 1.8), (-25., 0., 10.), 58., (1200, 1200), GAME), 'near': E((-42., -9., 1.7), (-28., -1., 6.), 84., (1200, 1200), GAME), 'wing': E((-26., -46., 1.8), (2., -8., 8.5), 66., (1400, 1000), GAME), 'above': E((-62., -58., 52.), (0., 0., 7.), 50., (1300, 1100), GAME), 'back': E((34., 46., 14.), (0., 4., 8.), 64., (1200, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('HollowCorner') or dict(at=[-1571.5, 1578.6, 47.6], turn=-17.2); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
