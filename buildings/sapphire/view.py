"""Pictures of the Sapphire Hotel on Səməd Vurğun street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((.65, -.62, 45.), 9, (1, .98, .94), -1.7); CLOUD = ((.8, -.3, 50.), 7, (1, .98, .95), -1.3)
V = {'photo': ((80.765, -14.744, 1.468, -1.33353, 0.32251, -0.02394, 1270.), (1000, 1778), (0, 200, 1000, 1500), SUN), 'drive': E((70., -34., 1.6), (18., -5., 20.), 80., (1500, 1200), SUN), 'door': E((62., 3., 1.7), (36., -2., 7.), 70., (1300, 1000), SUN), 'west': E((-72., -38., 1.7), (-20., -4., 22.), 80., (1300, 1100), ((-.6, -.7, 45.), 9, (1, .98, .94), -1.7)), 'back': E((85., 80., 75.), (0., 0., 18.), 46., (1300, 1000), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
