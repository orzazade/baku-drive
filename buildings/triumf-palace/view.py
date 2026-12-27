"""Pictures of the Triumf Palace. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'cross': E((52., -50., 1.6), (6., 0., 26.), 80., (1100, 1300), SUN), 'front': E((0., -62., 1.7), (0., -13., 30.), 72., (1000, 1300), GAME), 'near': E((22., -32., 1.6), (6., -13., 11.), 84., (1300, 1100), GAME), 'top': E((-26., -52., 62.), (0., -8., 56.), 46., (1300, 1000), GAME), 'mid': E((-14., -34., 24.), (-2., -13., 24.), 60., (1200, 1000), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('TriumfPalace') or dict(at=[777.2, 1750.8, 2.6], turn=130.5); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
