"""Pictures of the long tower with the rounded ends. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((-75., -62., 1.8), (-14., -26., 19.), 60., (1300, 1100), SUN), 'arches': E((-30., -39., 1.8), (0., -31., 6.), 70., (1400, 950), SUN), 'corner': E((75., -68., 12.), (22., -14., 23.), 50., (1300, 1100), SUN), 'court': E((-100., 5., 75.), (0., 2., 18.), 48., (1300, 1000), ((-.80, .15, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('RoundCourt') or dict(at=[247.7, 5195.1, 39.4], turn=-88.7); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
