"""Pictures of the palace with the silver dome on the sea road. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'road': E((-52., -66., 2.2), (-6., -28., 14.), 62., (1400, 1000), SUN), 'front': E((3., -78., 2.), (0., -28., 15.), 62., (1500, 950), SUN), 'east': E((62., -62., 6.), (8., -26., 14.), 56., (1300, 950), SUN), 'arch': E((10., -46., 7.), (0., -29., 12.5), 66., (1100, 1200), SUN), 'above': E((-70., -85., 70.), (0., -4., 10.), 48., (1400, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('SeaPalace') or dict(at=[-133.4, -3059.3, -11.8], turn=-20.4); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
