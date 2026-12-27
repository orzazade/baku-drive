"""Pictures of the house with the shell balconies. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((44., -36., 1.8), (17., -4., 10.), 66., (1300, 1200), SUN), 'corner': E((38., -20., 1.7), (19., -4., 10.5), 80., (1200, 1300), SUN), 'long': E((-6., -34., 1.8), (-2., -9., 9.), 84., (1400, 1000), GAME), 'above': E((62., -52., 48.), (4., 0., 8.), 48., (1300, 1100), SUN), 'back': E((-44., 44., 1.8), (0., 0., 9.), 66., (1200, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('ShellHouse') or dict(at=[-685.5, 56.1, -12.5], turn=70.9); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
