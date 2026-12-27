"""Pictures of the blue glass office tower. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'square': E((10., -92., 1.8), (0., -8., 24.), 46., (1200, 1300), SUN), 'avenue': E((40., -44., 1.8), (8., -4., 24.), 74., (1200, 1300), SUN), 'near': E((12., -26., 1.7), (2., -9., 6.), 84., (1400, 1000), SUN), 'above': E((62., -72., 88.), (0., 0., 24.), 44., (1200, 1300), SUN), 'back': E((-40., 48., 1.8), (0., 4., 24.), 70., (1200, 1300), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('BlueOffice') or dict(at=[-1664.2, 1570.6, 54.7], turn=-5.4); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
