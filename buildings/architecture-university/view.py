"""Pictures of Architecture and Construction University. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.5, -.75, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.3, .7, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((92., -80., 1.7), (6., 0., 28.), 62., (1300, 850), SUN), 'corner': E((85., -81., 1.7), (14., 0., 26.), 60., (1300, 850), SUN), 'street': E((-90., -60., 1.7), (0., 0., 26.), 66., (1300, 850), SUN), 'door': E((14., -32., 1.7), (0., -2., 6.), 62., (1300, 850), SUN), 'back': E((-85., 105., 40.), (0., 10., 26.), 58., (1300, 850), NORTH), 'air': E((110., -110., 110.), (0., 8., 22.), 46., (1300, 850), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
