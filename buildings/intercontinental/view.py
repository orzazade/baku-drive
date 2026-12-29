"""Pictures of InterContinental Bakı. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.5, -.75, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.3, .7, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((32., -23.75, 1.7), (8.3, 3.6, 18.8), 48.4, (1000, 1000), SUN), 'street': E((8., -48., 1.7), (0., 0., 17.), 62., (1200, 900), SUN), 'door': E((-4., -13., 1.7), (0., 4., 5.), 78., (1200, 800), SUN), 'corner': E((-46., -30., 1.7), (-14., 6., 17.), 64., (1000, 1000), SUN), 'air': E((45., -55., 62.), (0., 14., 18.), 48., (1200, 900), SUN), 'back': E((-40., 75., 50.), (0., 16., 17.), 50., (1200, 900), NORTH)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
