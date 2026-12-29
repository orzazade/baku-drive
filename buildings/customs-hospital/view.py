"""Pictures of Mərkəzi Gömrük Hospitalı. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.5, -.75, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.3, .7, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((25.3, -18., 1.6), (1., 4., 11.5), 74., (1300, 800), SUN), 'left': E((-34., -26., 1.7), (0., 0., 17.), 66., (1000, 1000), SUN), 'street': E((14., -46., 1.7), (0., 0., 18.), 56., (1000, 1000), SUN), 'door': E((8., -15., 1.7), (1., -3., 4.5), 66., (1300, 800), SUN), 'back': E((-52., 80., 40.), (0., 14., 18.), 48., (1000, 1000), NORTH), 'air': E((55., -70., 70.), (0., 12., 16.), 44., (1000, 1000), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
