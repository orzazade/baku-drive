"""Pictures of the Ministry of Foreign Affairs. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.7, -.6, 45.), 9, (1, .98, .94), -1.7); CLOUD = ((.8, -.3, 50.), 7, (1, .98, .95), -1.4)
V = {'photo': E((-63.12, -65.82, 1.92), (-37., -33., 10.5), 50., (1500, 1200), CLOUD), 'above': ((-78.33, -102.42, 47.57, .8378, -.2478, -.1518, 2997.), (1598, 780), (0, 0, 1598, 780), SUN), 'court': E((-6., -72., 1.7), (0., -10., 9.5), 78., (1600, 900), SUN), 'drive': E((52., -52., 1.7), (14., -26., 10.), 78., (1500, 1000), SUN), 'middle': E((-6., -34., 1.7), (-2., -4., 11.), 80., (1200, 1200), SUN), 'back': E((80., 80., 60.), (0., 4., 8.), 56., (1500, 1000), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
