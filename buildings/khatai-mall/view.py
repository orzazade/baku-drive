"""Pictures of the the shopping centre on Khatai avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-46., -36., 1.6), (8., -6., 18.), 84., (1500, 1100), GAME), 'snow': E((-58., -34., 1.6), (-14., -4., 16.), 70., (1200, 1200), GAME), 'front': E((22., -92., 1.7), (22., 0., 24.), 76., (1500, 1000), GAME), 'near': E((10., -30., 1.6), (30., -10., 9.), 84., (1400, 1000), GAME), 'above': E((-80., -110., 95.), (14., 14., 14.), 52., (1500, 1000), GAME), 'loggia': E((-60., -16., 22.), (-21., 3., 23.), 50., (1200, 1000), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('KhataiMall') or dict(at=[1567.6, 2237.1, -8.8], turn=132.8); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
