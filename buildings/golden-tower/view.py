"""Pictures of the the tower with the golden bay. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'avenue': E((38., -62., 1.8), (4., -24., 17.), 66., (1200, 1300), GAME), 'front': E((-6., -78., 1.8), (0., -24., 22.), 66., (1200, 1300), GAME), 'near': E((14., -50., 1.8), (0., -30., 10.), 88., (1400, 1100), GAME), 'above': E((58., -84., 74.), (0., -8., 28.), 55., (1200, 1300), GAME), 'back': E((-48., 52., 1.8), (0., 6., 22.), 74., (1200, 1200), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('GoldenTower') or dict(at=[-1561.4, 1520.5, 39.6], turn=73.8); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
