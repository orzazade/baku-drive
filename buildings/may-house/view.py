"""Pictures of the the house on 28 May street 7. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'photo': E((-11.0, -41.3, 1.7), (.6, -21.5, 10.6), 58., (1000, 1333), GAME), 'front': E((0., -46., 1.7), (0., -21., 9.), 60., (1500, 1050), GAME), 'near': E((-3., -31., 1.7), (1., -21., 9.), 88., (1000, 1300), GAME), 'above': E((-22., -48., 30.), (0., -15., 12.), 55., (1400, 1000), GAME), 'back': E((-34., 36., 1.8), (0., 10., 8.), 66., (1400, 900), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('MayHouse') or dict(at=[247.2, 608.3, -12.1], turn=154.0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
