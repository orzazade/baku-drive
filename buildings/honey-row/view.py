"""Pictures of the honey stone house with the three gables. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-24., -34., 1.9), (3., -6., 7.), 58., (1500, 1000), SUN), 'near': E((3., -19., 1.7), (8., -6., 6.5), 70., (1400, 1050), SUN), 'front': E((0., -52., 8.), (0., -6., 7.5), 52., (1800, 750), SUN), 'back': E((34., 40., 26.), (0., 0., 6.), 44., (1300, 900), ((.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('HoneyRow') or dict(at=[2752.4, 3325.2, 20.2], turn=230.6); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
