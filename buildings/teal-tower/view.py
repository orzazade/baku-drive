"""Pictures of the tower of green blue glass. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'square': E((-4., -84., 1.8), (0., -8., 19.), 40., (1200, 1200), SUN), 'street': E((27., -20., 1.7), (3., -9.5, 9.), 84., (1300, 1200), SUN), 'near': E((9., -23., 1.7), (6., -8., 5.), 84., (1300, 1000), SUN), 'above': E((46., -62., 60.), (0., 0., 17.), 50., (1300, 1200), SUN), 'back': E((-46., 34., 1.8), (0., 0., 17.), 66., (1200, 1100), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('TealTower') or dict(at=[-535.2, 228.4, -11.3], turn=-19.1); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
