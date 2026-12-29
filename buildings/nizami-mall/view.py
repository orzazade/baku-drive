"""Pictures of Nizami Mall. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((.75, -.45, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.5, .5, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((62.7, 38., 4.2), (12., 14., 27.), 92., (1500, 1125), SUN), 'south': E((68., -42., 2.1), (38., -20., 24.), 84., (1500, 1125), SUN), 'nose': E((-28., 176., 5.), (-18., 50., 36.), 42., (1000, 1400), NORTH), 'avenue': E((330., -420., 2.), (10., -10., 32.), 19., (1200, 900), SUN), 'drive': E((58., -18., 1.8), (22., 28., 14.), 84., (1500, 1000), SUN), 'back': E((-120., -150., 140.), (0., 5., 20.), 50., (1500, 1000), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
