"""Pictures of the stone palace office on Azerbaijan avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((-34., -62., 1.8), (-4., -26., 11.), 60., (1200, 1000), SUN), 'front': E((2., -66., 1.8), (0., -26., 11.), 54., (1300, 1000), SUN), 'near': E((-3., -43., 1.7), (8., -29., 4.6), 72., (1200, 1000), SUN), 'side': E((-29.5, -20., 1.8), (-20., 6., 7.), 72., (1200, 1000), SUN), 'above': E((-60., -60., 58.), (0., 0., 8.), 48., (1300, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('GranitePalace') or dict(at=[-776.5, 94.4, -2.4], turn=-109.0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
