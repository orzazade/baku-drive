"""Pictures of the Ministry of Finance; `corner` is about the spot of Mapillary 221465659786923. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'corner': E((40., -92., 2.), (12., -50., 13.), 78., (1300, 1100), SUN), 'front': E((1., -108., 1.7), (1., -58., 13.), 66., (1500, 1000), GAME), 'left': E((-46., -86., 1.7), (-8., -56., 12.), 80., (1400, 1000), GAME), 'door': E((-3., -73., 1.6), (1., -58., 6.5), 82., (1200, 1000), GAME), 'near': E((22., -72., 1.6), (24., -58., 9.), 84., (1000, 1300), SUN),
     'above': E((-70., -130., 75.), (0., -20., 10.), 50., (1400, 1000), GAME), 'back': E((60., 60., 20.), (0., 0., 10.), 60., (1400, 900), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('FinanceMinistry') or dict(at=[-558.4, 1932.8, 25.5], turn=-106.1); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
