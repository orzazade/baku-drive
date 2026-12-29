"""Pictures of the World Business Center. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.5, -.75, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.3, .7, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((-116.8, -182.7, -.9), (0., 0., 46.), 34., (1000, 1300), SUN), 'corner': E((44., -62., 1.7), (0., 0., 36.), 62., (900, 1200), SUN), 'street': E((36.9, -112.7, 1.6), (4., 0., 38.), 44., (900, 1300), SUN), 'shop': E((34., 20., 1.7), (12., -6., 8.), 84., (1500, 1000), SUN), 'back': E((-70., 90., 60.), (0., 0., 40.), 52., (900, 1100), NORTH), 'air': E((90., -100., 120.), (0., 0., 40.), 44., (1000, 1200), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
