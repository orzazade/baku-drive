"""Pictures of the long cream house on the square. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'square': E((-38., -36., 1.8), (-4., -7., 8.), 62., (1500, 900), SUN), 'east': E((40., -20., 1.8), (12., -7., 8.), 62., (1400, 1000), SUN), 'near': E((22., -16., 1.7), (27., -7., 4.5), 74., (1300, 1000), SUN), 'back': E((50., 45., 30.), (0., 6., 7.), 48., (1400, 900), ((.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('SquareRow') or dict(at=[407.9, 1229.6, -2.0], turn=-18.0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
