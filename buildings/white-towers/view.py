"""Pictures of the long white towers with the porch. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'west': E((66., -52., 2.), (0., -24., 20.), 62., (1500, 1150), SUN), 'east': E((-105., -6., 4.), (-42., -6., 27.), 40., (1200, 1150), ((-.80, -.35, 42.), 11, (1, .98, .94), -1.7)), 'porch': E((15., -41., 1.7), (0., -26., 5.5), 74., (1400, 1000), SUN), 'back': E((70., 85., 75.), (0., -2., 18.), 48., (1400, 1100), ((.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('WhiteTowers') or dict(at=[2531.0, 2061.0, -12.5], turn=178.64); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
