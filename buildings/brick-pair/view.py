"""Pictures of the pair of red brick blocks. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((14., -62., 1.8), (4., -14., 18.), 80., (1400, 1200), GAME), 'near': E((36., -34., 1.7), (30., -16., 6.), 84., (1300, 1100), GAME), 'corner': E((66., -50., 1.8), (34., -6., 20.), 66., (1200, 1300), GAME), 'above': E((70., -110., 90.), (0., 0., 18.), 48., (1300, 1200), GAME), 'back': E((-62., 60., 1.8), (0., 4., 22.), 72., (1300, 1200), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('BrickPair') or dict(at=[-419.4, 1854.8, 25.6], turn=73.6); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
