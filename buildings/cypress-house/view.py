"""Pictures of the stone house behind the cypresses. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-34., -20., 1.8), (-9., -4., 7.5), 66., (1300, 1100), SUN), 'street': E((-22., -17., 1.8), (-3., -6., 8.), 84., (1300, 1200), SUN), 'near': E((-9., -14., 1.7), (-8., -6.8, 7.), 88., (1200, 1200), SUN), 'above': E((-34., -40., 34.), (0., 0., 6.), 46., (1300, 1000), SUN), 'back': E((30., 24., 1.8), (0., 0., 7.), 62., (1200, 900), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('CypressHouse') or dict(at=[-610.9, 1933.0, 31.5], turn=73.9); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
