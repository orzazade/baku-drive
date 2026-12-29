"""Pictures of Dəmirçi Tower. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.5, -.75, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.3, .7, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((-30.4, -26.3, 1.6), (0., 0., 14.), 60., (900, 1200), SUN), 'left': E((-24.6, -40., 1.7), (0., 0., 48.), 74., (800, 1200), SUN), 'street': E((28.5, -55.7, 1.5), (7.2, -8.2, 31.3), 62.9, (900, 1200), SUN), 'door': E((-7., -15., 1.7), (1., 0., 4.), 75., (1200, 800), SUN), 'back': E((-70., 95., 60.), (0., 14., 50.), 60., (900, 1200), NORTH), 'air': E((80., -90., 130.), (0., 12., 50.), 50., (900, 1200), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
