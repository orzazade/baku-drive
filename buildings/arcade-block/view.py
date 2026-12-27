"""Pictures of the high block over the stone arcade. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-34., -23., 1.2), (2., -13., 7.), 66., (1500, 1050), SUN), 'arches': E((-3., -27., 2.), (4., -13., 6.), 72., (1400, 1000), SUN), 'front': E((-34., -80., 24.), (0., 0., 26.), 46., (1000, 1300), SUN), 'back': E((48., 60., 60.), (0., 0., 24.), 46., (1100, 1200), ((.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('ArcadeBlock') or dict(at=[343.6, 1834.0, 25.6], turn=342.5); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
