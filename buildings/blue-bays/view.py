"""Pictures of the trade centre with the blue round bays. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-40., -30., 1.8), (0., -7., 7.5), 62., (1500, 1000), SUN), 'near': E((-14., -21., 1.7), (-1., -8., 7.), 78., (1300, 1000), SUN), 'west': E((60., -24., 1.8), (18., -8., 7.5), 50., (1400, 950), SUN), 'back': E((48., 46., 34.), (2., 0., 5.), 46., (1300, 900), ((.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('BlueBays') or dict(at=[3781.2, 6373.4, 32.1], turn=180.3); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
