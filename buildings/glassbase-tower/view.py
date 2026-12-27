"""Pictures of the the tower on a glass base. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-62., -21., 1.8), (-22., -6., 13.), 62., (1400, 1100), GAME), 'near': E((-47., -21., 1.8), (-20., -7., 9.), 80., (1400, 1000), GAME), 'street': E((36., -24., 1.7), (8., -8., 8.), 78., (1400, 1000), GAME), 'above': E((-60., -62., 62.), (-6., 2., 22.), 55., (1200, 1300), GAME), 'back': E((-30., 40., 1.8), (-8., 8., 12.), 74., (1200, 1200), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('GlassbaseTower') or dict(at=[677.6, 1684.9, 21.6], turn=-59.7); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
