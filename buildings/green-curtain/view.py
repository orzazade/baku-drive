"""Pictures of the office tower with the green glass curtain. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((40., -58., 1.8), (-1., -8., 20.), 58., (1200, 1100), SUN), 'south': E((42., -110., 14.), (0., -8., 28.), 34., (1100, 1200), SUN), 'near': E((8., -30., 1.7), (-5., -12., 5.5), 74., (1300, 1000), SUN), 'above': E((-55., -60., 70.), (0., 0., 26.), 50., (1100, 1200), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('GreenCurtain') or dict(at=[411.9, 4166.4, 37.4], turn=-17.2); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
