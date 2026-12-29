"""Pictures of İdman Sarayı. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.3, -.8, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.5, .6, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((66.9, -40.4, 1.9), (24., -26., 11.), 74., (1300, 1300), SUN), 'middle': E((11.2, -42., 1.6), (-16., -26., 11.), 80., (1300, 1300), SUN), 'north': E((-43.6, -54., 1.6), (4., -26., 9.), 60., (1300, 1000), SUN), 'drive': E((0., -44., 1.8), (-30., -26., 9.), 84., (1500, 1000), SUN), 'back': E((10., 80., 5.), (8., 20., 9.), 78., (1500, 1000), NORTH), 'above': E((-120., -110., 80.), (0., 0., 8.), 50., (1500, 1000), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
