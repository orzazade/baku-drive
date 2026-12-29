"""Pictures of the State Maritime Academy on Zərifə Əliyeva street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.65, -.62, 45.), 9, (1, .98, .94), -1.7); CLOUD = ((.3, -.6, 50.), 7, (1, .98, .95), -1.3)
V = {'photo': ((13.698, -55.753, 25.678, -.3023, -.3210, -.0146, 617.9), (900, 600), (0, 0, 900, 600), CLOUD), 'drive': E((-36., -50., 1.6), (-8., -18., 9.), 76., (1500, 1000), SUN), 'door': E((-3., -47., 1.7), (2., -25., 9.), 80., (1200, 1100), SUN), 'back': E((60., 55., 45.), (0., 0., 8.), 44., (1300, 1000), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
