"""Pictures of the building of the Heydar Aliyev Foundation at Azneft square. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.35, -.80, 45.), 9, (1, .98, .94), -1.7); CLOUD = ((-.3, -.9, 45.), 1.5, (1, .98, .96), -1.1)
V = {'photo': ((-51.706, -53.068, 1.472, .722, .054, .014, 1392.), (1920, 2392), (0, 0, 1920, 1428), CLOUD), 'drive': E((-40., -46., 1.3), (-14., -14., 14.), 75., (1500, 1000), SUN), 'door': E((-5., -38., 1.7), (-5., -22., 8.5), 62., (1200, 1100), SUN), 'back': E((62., 50., 40.), (-3., 0., 16.), 44., (1300, 1000), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
