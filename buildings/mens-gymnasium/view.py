"""Pictures of the building of the men's gymnasium on Füzuli street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.45, -.8, 45.), 9, (1, .98, .94), -1.7); CLOUD = ((.8, -.3, 50.), 7, (1, .98, .95), -1.5)
V = {'photo': ((-39.09, -56.35, 1.48, .6877, .3473, -.0244, 1486.), (1600, 1200), (0, 0, 1600, 1200), CLOUD), 'front': ((-15.3, -48.76, 2.55, .0192, .4817, 0., 1598.), (1600, 1848), (0, 0, 1600, 1848), CLOUD), 'corner': E((-64.49, -65.48, 1.5), (-28., -24., 10.5), 62., (1500, 1000), SUN), 'west': E((-59.07, 12., 2.6), (-39.3, -4., 10.5), 100., (1500, 1000), ((-.8, -.35, 40.), 9, (1, .98, .94), -1.7)), 'stairs': E((-52., -10.05, 1.7), (-39.5, -10.05, 11.5), 62., (900, 1300), ((-.8, -.35, 40.), 9, (1, .98, .94), -1.7)), 'east': E((48., -62., 1.7), (6., -26., 11.), 72., (1500, 1000), SUN), 'back': E((70., 70., 48.), (-6., -4., 8.), 56., (1500, 1000), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
