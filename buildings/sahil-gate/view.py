"""Pictures of the house over the metro station Sahil. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((-.45, -.70, 38.), 11, (1, .98, .94), -1.7); LATE = ((.75, -.45, 36.), 11, (1, .98, .94), -1.7)
V = {'driver': E((9., -13., 1.5), (-1., 0., 5.), 74., (1300, 1000), SUN), 'gate': E((.6, -8.5, 1.65), (0., 0., 3.4), 64., (1200, 1100), SUN), 'porch': E((.3, .6, 1.6), (0., 6., 2.), 74., (1200, 1000), SUN), 'corner': E((66., -26., 1.7), (32., 8., 20.), 64., (1200, 1200), LATE), 'out': E((55., 27., 1.6), (41., 35., 4.6), 74., (1300, 1000), LATE), 'above': E((85., -70., 60.), (12., 18., 18.), 45., (1300, 1000), LATE), 'south': E((-62., -26., 30.), (-10., 8., 28.), 60., (1200, 1100), SUN), 'yard': E((-12., 60., 40.), (24., 24., 18.), 60., (1200, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['SahilHouse']; surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
