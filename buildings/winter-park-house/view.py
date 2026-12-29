"""Pictures of the stone house at the Winter Park. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from ground import AT, TURN
E = view.eye; SUN = ((-.5, -.75, 45.), 9, (1, .98, .94), -1.7); NORTH = ((.3, .7, 45.), 9, (1, .98, .95), -1.6)
V = {'photo': E((69.3, -43.4, 1.6), (46., 0., 24.), 62., (1100, 1300), SUN), 'corner': E((64., -19.1, 1.6), (48., 2., 15.), 80., (1100, 1200), SUN), 'park': E((-122., -102.7, 1.8), (10., 0., 22.), 52., (1500, 900), SUN), 'drive': E((20., -13., 1.7), (-22., -2., 12.), 84., (1500, 1100), SUN), 'front': E((-10.5, -46., 1.7), (-10.5, 0., 19.), 74., (1500, 1100), SUN), 'back': E((20., 95., 30.), (5., 10., 18.), 70., (1500, 1000), NORTH), 'air': E((120., -130., 90.), (5., 10., 18.), 48., (1500, 1000), SUN)}


def ground(plain): import surround; surround.show(plain, here, AT, TURN, level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
