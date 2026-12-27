"""Pictures of the the fire station with the domes. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'front': E((0., -42., 1.7), (0., -11., 8.), 62., (1500, 950), GAME), 'left': E((-30., -30., 1.7), (-3., -8., 8.), 66., (1400, 1000), GAME), 'gate': E((-5., -21., 1.6), (-8., -11., 4.5), 80., (1300, 1000), GAME), 'above': E((-26., -34., 28.), (0., -4., 10.), 58., (1400, 1000), GAME), 'back': E((26., 30., 1.8), (0., 6., 7.), 66., (1400, 900), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('DomeHouse') or dict(at=[5097.7, 4863.8, 24.2], turn=147.5); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
