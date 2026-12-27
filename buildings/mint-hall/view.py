"""Pictures of the hall with the curved glass front. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'left': E((-46., -44., 1.8), (-3., -10., 10.), 62., (1400, 950), SUN), 'front': E((6., -46., 1.8), (6., -10., 9.5), 66., (1400, 950), SUN), 'near': E((12., -25., 1.7), (0., -13., 5.), 74., (1300, 1000), SUN), 'back': E((50., 60., 40.), (0., 6., 6.), 50., (1300, 950), ((.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('MintHall') or dict(at=[1841.3, 4379.9, 25.2], turn=57.9); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
