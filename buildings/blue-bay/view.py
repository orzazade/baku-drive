"""Pictures of the house with the blue bay. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((-22., -40., 1.8), (0., -14., 8.), 62., (1300, 1100), GAME), 'front': E((2., -38., 1.8), (0., -14., 8.5), 56., (1300, 1100), GAME), 'near': E((8., -24., 1.7), (0., -15., 8.), 84., (1200, 1200), GAME), 'above': E((34., -52., 44.), (0., -2., 6.), 46., (1300, 1100), GAME), 'back': E((26., 36., 1.8), (0., 2., 8.), 66., (1200, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('BlueBay') or dict(at=[-1087.6, 1889.8, 31.6], turn=163.8); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
