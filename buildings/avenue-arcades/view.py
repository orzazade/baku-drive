"""Pictures of the long house with rows of pointed arches on Inshaatchilar avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-34., -24., 1.8), (-12., -6., 8.), 70., (1400, 1000), SUN), 'street': E((-12., -19., 1.8), (-20., -6., 8.), 80., (1200, 1200), SUN), 'near': E((-24., -13., 1.7), (-26., -6., 7.5), 92., (1200, 1200), SUN), 'above': E((-30., -52., 34.), (0., 0., 6.), 56., (1400, 900), SUN), 'back': E((34., 34., 1.8), (0., 0., 8.), 66., (1200, 900), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('AvenueArcades') or dict(at=[-1578.9, 1620.9, 47.7], turn=110.3); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
