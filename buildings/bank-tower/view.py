"""Pictures of the the bank tower. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((36., -48., 1.7), (6., -8., 17.), 74., (1300, 1200), GAME), 'near': E((22., -30., 1.7), (6., -13., 7.), 85., (1400, 1100), GAME), 'above': E((62., -74., 72.), (2., 0., 27.), 55., (1200, 1300), GAME), 'back': E((-34., 46., 1.7), (0., 8., 22.), 74., (1200, 1200), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('BankTower') or dict(at=[804.1, 1048.0, -16.1], turn=49.7); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
