"""Pictures of Bakı Slavyan Universiteti. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.35, -.8, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.8, .1, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((40.3, -35.7, 1.6), (33.6, 4., 6.2), 58., (1300, 730), SUN), 'street': E((58., -46., 1.7), (14., 8., 8.5), 62., (1300, 800), SUN), 'door': E((30., -17., 1.7), (26.5, 3., 5.6), 66., (1300, 800), SUN), 'north': E((64., -3., 1.7), (36., 12., 9.), 62., (1100, 800), NORTH), 'wing': E((8., -30., 1.7), (-8., 4., 8.), 72., (1200, 800), SUN), 'air': E((60., -60., 62.), (0., 16., 6.), 48., (1200, 900), SUN), 'back': E((-62., 88., 55.), (0., 18., 6.), 48., (1200, 900), NORTH)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
