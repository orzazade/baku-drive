"""Pictures of the round tower of blue glass. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-62., -46., 1.8), (-4., -14., 21.), 60., (1200, 1100), SUN), 'near': E((-36., -44., 1.7), (2., -20., 9.), 70., (1300, 1000), SUN), 'south': E((95., -75., 12.), (2., -4., 23.), 36., (1100, 1100), SUN), 'back': E((-50., 75., 50.), (0., 0., 20.), 44., (1200, 1100), ((-.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('BlueDrum') or dict(at=[3116.9, 5183.1, 24.1], turn=90); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
