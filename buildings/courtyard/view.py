"""Pictures of the Courtyard by Marriott on the Winter Park. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.45, -.8, 45.), 9, (1, .98, .94), -1.7); CLOUD = ((.8, -.3, 50.), 7, (1, .98, .95), -1.3)
V = {'photo': ((-3.671, -50.336, 5.415, .259, .038, .026, 1746.), (1806, 1204), (0, 0, 1806, 1204), SUN), 'drive': E((52., -38., 1.7), (-2., -20., 20.), 80., (1500, 1200), SUN), 'west': E((-108., -62., 1.7), (-40., -20., 24.), 70., (1500, 1200), SUN), 'east': E((112., -48., 1.7), (60., -10., 26.), 80., (1400, 1300), SUN), 'park': E((3.4, -120., 3.), (3.4, -20., 24.), 76., (1800, 900), SUN), 'back': E((120., 110., 70.), (0., 0., 14.), 56., (1500, 1000), ((.6, .7, 45.), 9, (1, .98, .94), -1.7))}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
