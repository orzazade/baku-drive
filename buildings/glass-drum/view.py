"""Pictures of the shopping house with the round glass drum on Inshaatchilar avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-40., -40., 1.8), (-4., -10., 6.), 62., (1400, 900), SUN), 'street': E((-22., -36., 1.8), (2., -14., 6.5), 70., (1300, 900), SUN), 'near': E((2., -30., 1.7), (0., -15., 5.5), 84., (1200, 1000), SUN), 'above': E((-50., -50., 40.), (0., 4., 3.), 52., (1300, 900), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('GlassDrum') or dict(at=[-1598.4, 1740.8, 50.7], turn=-69.7); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
