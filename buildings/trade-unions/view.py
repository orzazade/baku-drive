"""Pictures of the House of the Trade Unions on İstiqlaliyyət street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.55, -.70, 42.), 9, (1, .98, .94), -1.7); CLOUD = ((.3, -.6, 50.), 7, (1, .98, .95), -1.3)
V = {'photo': ((38.115, -36.721, 2.257, -.826, .192, .024, 1133.), (1106, 830), (0, 0, 1106, 830), CLOUD), 'drive': E((-42., -44., 1.6), (-6., -15., 10.), 76., (1500, 1000), SUN), 'door': E((3., -36., 1.7), (-.2, -15., 7.), 76., (1200, 1100), SUN), 'corner': E((50., -40., 1.7), (18., -8., 11.), 76., (1300, 1000), ((.75, -.55, 42.), 9, (1, .98, .94), -1.7)), 'back': E((45., 60., 45.), (0., 0., 8.), 46., (1300, 1000), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
