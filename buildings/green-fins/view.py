"""Pictures of the office tower of dark green glass. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((62., -36., 1.8), (14., -14., 15.), 66., (1100, 1300), SUN), 'near': E((36., -29., 1.7), (6., -20., 9.), 78., (1300, 1000), SUN), 'avenue': E((-30., -95., 14.), (0., -12., 18.), 44., (1300, 1000), SUN), 'back': E((-60., 75., 62.), (0., 0., 16.), 46., (1300, 1000), ((-.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('GreenFins') or dict(at=[-643.3, 3201.9, 40.5], turn=163.55); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
