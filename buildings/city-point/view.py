"""Pictures of City Point. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.5, -.75, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.3, .7, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((-47.3, -55.1, 1.6), (-1., -4., 21.), 58., (1000, 1300), SUN), 'east': E((92.9, -31., 2.), (0., 0., 22.), 48., (1200, 1000), SUN), 'south': E((-8., -95., 1.7), (0., 0., 22.), 50., (1000, 1200), SUN), 'entrance': E((-34., -2., 1.7), (-10., 6., 9.), 84., (1500, 1100), SUN), 'back': E((-60., 85., 30.), (0., 10., 18.), 52., (1200, 1000), NORTH), 'air': E((-85., -100., 95.), (0., 0., 18.), 42., (1200, 1000), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
