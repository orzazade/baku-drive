"""Pictures of the dark hall like an open fan, Azad Humbatov street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'west': E((-44., -8., 1.8), (-6., 0., 8.5), 58., (1300, 1000), SUN), 'east': E((10., 44., 1.8), (4., 0., 8.5), 58., (1300, 1000), GAME), 'south': E((22., -36., 1.8), (2., -4., 8.), 54., (1300, 1000), SUN), 'above': E((-34., -34., 40.), (0., 0., 6.), 48., (1200, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('FanHall') or dict(at=[1530.3, 4003.6, 25.1], turn=0); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
