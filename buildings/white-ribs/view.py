"""Pictures of the brown block with the white ribs. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((34., -38., 1.8), (3., -10., 14.), 60., (1200, 1100), SUN), 'near': E((8., -26., 1.7), (1., -11., 8.), 74., (1300, 1000), SUN), 'front': E((-22., -62., 12.), (0., -8., 15.), 44., (1200, 1000), SUN), 'back': E((-45., 48., 42.), (0., 0., 13.), 44., (1200, 1000), ((-.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('WhiteRibs') or dict(at=[1543.9, 2862.3, 9.5], turn=43.3); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
