"""Pictures of the corner house on the terrace wall. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-27., -27., 1.8), (-7., -6., 11.), 66., (1200, 1200), SUN), 'street': E((-22., 2., 1.8), (-7., -4., 11.), 80., (1100, 1200), SUN), 'near': E((-12., -19., 1.7), (-7., -7., 12.), 84., (1100, 1200), SUN), 'above': E((-34., -34., 38.), (0., 0., 9.), 46., (1300, 1000), SUN), 'back': E((26., 24., 1.8), (0., 0., 11.), 62., (1200, 900), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('TerraceHouse') or dict(at=[-1385.7, 1825.1, 41.7], turn=165.0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
