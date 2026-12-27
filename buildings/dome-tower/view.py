"""Pictures of the tower with the round corner. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'square': E((52., -66., 1.8), (4., -4., 18.), 52., (1300, 1300), SUN), 'corner': E((34., -36., 1.8), (10., -12., 17.), 78., (1100, 1400), SUN), 'near': E((10., -30., 1.7), (2., -18., 7.), 88., (1300, 1100), SUN), 'above': E((66., -72., 72.), (0., 0., 15.), 44., (1300, 1200), SUN), 'back': E((-48., 44., 1.8), (0., 2., 16.), 64., (1200, 1200), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('DomeTower') or dict(at=[-580.3, 217.1, -9.3], turn=-18.7); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
