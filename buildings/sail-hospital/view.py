"""Pictures of the white hospital with the leaning tower. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'wall': E((-62., -72., 1.7), (-72., -61., 1.8), 70., (1200, 800), SUN), 'left': E((-120., -110., 8.), (-55., -20., 26.), 60., (1200, 1000), SUN), 'back': E((60., 170., 60.), (-15., 20., 18.), 50., (1300, 1000), ((.35, .80, 45.), 11, (1, .98, .94), -1.7)), 'corner': E((52., -125., 2.), (-24., -20., 28.), 62., (1500, 1150), SUN), 'avenue': E((-28., -118., 2.), (-30., -40., 25.), 62., (1500, 1100), SUN), 'near': E((-2., -62., 1.7), (-27., -38., 9.), 74., (1400, 1000), SUN), 'above': E((90., -110., 100.), (-20., 15., 15.), 50., (1500, 1100), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('SailHospital') or dict(at=[4804.8, 4625.5, 14.3], turn=142.7); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
