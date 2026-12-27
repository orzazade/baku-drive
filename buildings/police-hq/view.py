"""Pictures of the the police headquarters. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-18., -56., 1.6), (0., -16., 9.), 68., (1600, 900), GAME), 'near': E((8., -24., 1.7), (-1., -16., 9.), 95., (1400, 1100), GAME), 'above': E((52., -62., 42.), (0., -4., 6.), 55., (1500, 1000), GAME), 'back': E((-34., 46., 14.), (0., 6., 6.), 70., (1500, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('PoliceHQ') or dict(at=[1694.2, 1880.3, -15.9], turn=-99.6); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
