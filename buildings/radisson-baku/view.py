"""Pictures of Radisson Hotel Baku. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.5, -.75, 45.), 9, (1, .98, .94), -1.7); NORTH = ((-.6, .6, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((101.6, -6.05, 1.56), (23.2, 2.4, 24.1), 14., (600, 1074), SUN), 'street': E((-30., -72., .7), (0., 0., 15.), 62., (1300, 800), SUN), 'door': E((62., -16., .7), (40., 0., 6.), 74., (1300, 800), SUN), 'prow': E((-42., -22., .7), (-20., 0., 22.), 72., (1000, 1000), SUN), 'entry': E((-6., -13., .7), (-23., 1., 3.5), 72., (1300, 800), SUN), 'side': E((-62., 62., 1.7), (-26., 14., 13.), 62., (1200, 900), NORTH), 'air': E((75., -70., 62.), (0., 12., 14.), 48., (1200, 900), SUN), 'back': E((-62., 88., 55.), (0., 18., 12.), 48., (1200, 900), NORTH)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
