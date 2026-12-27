"""Pictures of the shop house with the blue glass wall at the crossing of Abbas Mirza Sharifzadeh street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-16., -30., 1.8), (-1., -4., 6.8), 48., (1300, 1000), SUN), 'front': E((1., -26., 1.8), (0., -5., 6.8), 52., (1300, 900), SUN), 'near': E((-6., -13., 1.7), (0., -5., 5.), 84., (1200, 1000), SUN), 'above': E((-26., -26., 24.), (0., 0., 5.), 46., (1300, 900), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('MirrorShop') or dict(at=[-3457.3, 2733.4, 120.7], turn=-97.3); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
