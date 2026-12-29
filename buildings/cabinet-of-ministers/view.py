"""Pictures of the Cabinet of Ministers on Lermontov street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.45, -.80, 45.), 9, (1, .98, .94), -1.7); CLOUD = ((-.6, -.6, 45.), 3, (1, .98, .96), -1.4)
V = {'photo': ((55.37, -203.85, 55.93, 5.98, -.26, -.02, 2410.), (1600, 1200), (0, 120, 1600, 560), CLOUD), 'drive': E((-24., -36., 1.3), (4., 0., 9.), 72., (1500, 900), SUN), 'corner': E((-78., -30., .2), (-52., 4., 8.), 78., (1500, 900), SUN), 'tower': E((-140., 14., 1.5), (-108., 48., 13.), 72., (1300, 1000), SUN), 'back': E((70., 90., 60.), (-10., 10., 8.), 60., (1300, 800), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
