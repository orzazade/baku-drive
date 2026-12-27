"""Pictures of the house with the hotel and the market. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-30., -52., 1.8), (-1., -22., 15.), 72., (1200, 1300), GAME), 'near': E((-13., -36., 1.7), (-1., -25., 3.6), 84., (1400, 1000), GAME), 'hotel': E((24., -34., 2.4), (11., 2., 10.), 78., (1300, 1200), SUN), 'lane': E((17., -14., 1.7), (10.5, 8., 6.), 80., (1300, 1000), SUN), 'above': E((-62., -72., 78.), (0., 0., 24.), 52., (1200, 1300), GAME), 'back': E((-34., 56., 1.8), (0., 10., 22.), 74., (1200, 1200), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('HotelFlats') or dict(at=[429.3, 1819.2, 32.7], turn=-107.5); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
