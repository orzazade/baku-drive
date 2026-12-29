"""Pictures of the State Theatre of Young Spectators on Nizami street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.75, -.55, 45.), 9, (1, .98, .94), -1.7); CLOUD = ((.8, -.5, 50.), 6, (1, .98, .95), -1.4)
V = {'photo': ((-43.846, -35.360, 2.045, 1.031, .203, .011, 1964.), (1920, 1346), (0, 0, 1920, 1346), CLOUD), 'drive': E((36., -36., 1.6), (6., -16., 8.), 78., (1500, 1000), SUN), 'door': E((9., -31., 1.7), (1., -14., 5.5), 80., (1300, 1000), SUN), 'back': E((62., 50., 40.), (0., 0., 10.), 44., (1300, 1000), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
