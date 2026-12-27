"""Pictures of the house with the corner turret. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((38., -32., 1.8), (3., -4., 12.), 70., (1400, 1300), SUN), 'corner': E((34., -14., 1.8), (13., -4., 14.), 84., (1100, 1400), SUN), 'near': E((8., -18., 1.7), (0., -7., 6.), 88., (1300, 1100), SUN), 'above': E((44., -46., 46.), (2., 0., 11.), 44., (1300, 1200), SUN), 'back': E((-34., 32., 1.8), (0., 2., 12.), 66., (1200, 1100), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('TurretHouse') or dict(at=[-141.0, -132.9, -14.8], turn=-36.1); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
