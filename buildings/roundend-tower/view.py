"""Pictures of the stone tower with round ends. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((44., -36., 1.8), (2., -4., 18.), 66., (1200, 1300), SUN), 'near': E((25., -20.5, 1.7), (7., -13.5, 5.6), 84., (1300, 1100), SUN), 'end': E((44., -8., 1.8), (12., 0., 12.), 72., (1200, 1200), SUN), 'above': E((52., -58., 62.), (0., 0., 19.), 50., (1200, 1300), SUN), 'back': E((-40., 46., 1.8), (0., 0., 18.), 66., (1200, 1200), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('RoundendTower') or dict(at=[-176.7, 386.8, -13.6], turn=161.5); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
