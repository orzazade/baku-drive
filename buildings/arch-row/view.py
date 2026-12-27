"""Pictures of the long house with the shop arches on Nizami street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((8., -27., 1.8), (44., -9., 8.), 66., (1500, 1000), SUN), 'west': E((-30., -30., 1.8), (10., -8., 9.), 66., (1500, 1000), SUN), 'bay': E((38., -16., 1.7), (45., -8.5, 3.6), 74., (1300, 1000), SUN), 'back': E((75., 45., 32.), (18., 0., 8.), 50., (1400, 900), ((.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('ArchRow') or dict(at=[410.8, 590.7, -20.0], turn=-24.3); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
