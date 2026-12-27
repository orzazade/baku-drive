"""Pictures of the long house with two gates on Azerbaijan avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-100., -44., 1.8), (-58., -14., 9.), 60., (1400, 1000), SUN), 'street': E((-52., -38., 1.8), (-24., -17.6, 8.5), 72., (1300, 1000), SUN), 'near': E((-56., -27., 1.7), (-63., -17.6, 8.), 90., (1100, 1200), SUN), 'above': E((-100., -100., 60.), (-10., 0., 4.), 60., (1400, 900), SUN), 'back': E((10., 34., 1.8), (-20., 0., 9.), 80., (1300, 900), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('TwinGates') or dict(at=[-875.5, 447.4, -4.3], turn=-108.3); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
