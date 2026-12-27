"""Pictures of the stone house with loggias. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((-22., -42., 1.8), (2., -5., 11.), 74., (1400, 1100), SUN), 'end': E((38., -26., 1.8), (18., -5., 10.5), 74., (1300, 1200), SUN), 'near': E((3., -20., 1.7), (13., -5., 7.), 84., (1300, 1200), SUN), 'above': E((52., -62., 50.), (0., 0., 9.), 48., (1300, 1100), SUN), 'back': E((-46., 38., 1.8), (0., 4., 10.), 66., (1300, 1000), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('LoggiaHouse') or dict(at=[-1608.0, 1681.0, 50.8], turn=-70.0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
