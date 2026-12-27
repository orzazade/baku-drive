"""Pictures of the cream stone office house on Hasan bey Zardabi avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-26., -42., 1.8), (-2., -20., 9.), 62., (1300, 1000), SUN), 'front': E((2., -46., 1.8), (0., -20., 9.5), 60., (1400, 900), SUN), 'near': E((-6., -36., 1.7), (0., -20., 8.), 78., (1200, 1000), SUN), 'above': E((-50., -50., 40.), (0., 0., 6.), 52., (1300, 900), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('CreamWings') or dict(at=[-3071.7, 3679.7, 115.7], turn=-61.2); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
