"""Pictures of the Sheikh Ibrahim mosque on Asaf Zeynalli street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'front': E((.4, -11.5, 1.7), (0., -2.5, 2.2), 58., (1500, 800), SUN), 'street': E((8.6, -6.2, 1.7), (-1., -2.4, 2.3), 66., (1200, 1000), SUN), 'door': E((3.4, -6.2, 1.6), (3.6, -2.4, 2.0), 62., (1000, 1100), SUN), 'window': E((-.3, -5.2, 1.7), (.1, -2.4, 2.2), 58., (1000, 1000), SUN), 'above': E((-12., -14., 12.), (0., 0., 1.5), 46., (1200, 900), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('IbrahimMosque') or dict(at=[-677.7, -593.2, -12.3], turn=-1.0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
