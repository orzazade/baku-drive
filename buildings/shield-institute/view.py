"""Pictures of the curved concrete house of the design institutes. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((62., -70., 1.8), (6., -4., 17.), 58., (1300, 950), SUN), 'front': E((6., -62., 1.8), (2., -8., 18.), 66., (1400, 950), SUN), 'near': E((22., -26., 1.7), (14., -5., 14.), 66., (1100, 1000), SUN), 'west': E((-78., -22., 1.8), (-34., 6., 18.), 56., (1200, 1000), SUN), 'above': E((-60., 80., 60.), (0., 0., 12.), 52., (1300, 1000), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('ShieldInstitute') or dict(at=[-2965.4, 3636.0, 106.7], turn=-7.0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
