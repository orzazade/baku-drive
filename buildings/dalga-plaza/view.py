"""Pictures of Dalğa Plaza. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.4, -.7, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.3, .7, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((74.3, -18.7, 1.6), (12., -4., 20.), 62., (1100, 1500), SUN), 'front': E((12.5, -22.4, 1.7), (-9., -8., 14.), 88., (1300, 1300), SUN), 'north': E((-125., -37.6, 1.7), (0., -4., 19.), 30., (1000, 1300), SUN), 'drive': E((40., -28., 1.8), (-2., -10., 16.), 84., (1500, 1100), SUN), 'back': E((86., 128., 2.4), (0., 6., 20.), 34., (1400, 1000), NORTH), 'hill': E((190., -360., 98.), (0., 0., 22.), 11., (1300, 1100), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
