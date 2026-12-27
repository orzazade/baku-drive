"""Pictures of the cream tower with two round ends. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-62., -34., 1.8), (-4., 0., 19.), 60., (1200, 1300), GAME), 'end': E((-46., 22., 1.8), (-12., 0., 14.), 72., (1200, 1300), GAME), 'near': E((-30., -13., 1.7), (-14., -2., 4.5), 84., (1400, 1000), GAME), 'above': E((-58., -66., 72.), (0., 0., 20.), 50., (1200, 1300), GAME), 'back': E((46., 40., 1.8), (4., 0., 19.), 64., (1200, 1200), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('BowedTower') or dict(at=[747.7, 1700.8, 8.6], turn=44.0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
