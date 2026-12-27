"""Pictures of the Ministry of Justice; `park` is about the spot of Mapillary 499017977768731. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'park': E((9., -98., 1.6), (-4., -31., 9.), 60., (1500, 900), GAME), 'front': E((-8., -72., 1.7), (-8., -31., 8.5), 80., (1500, 850), GAME), 'near': E((-18., -46., 1.6), (-7., -31., 7.5), 84., (1300, 1100), GAME), 'east': E((52., -52., 1.6), (20., -22., 9.), 70., (1400, 900), SUN), 'above': E((-50., -95., 60.), (0., -5., 8.), 52., (1400, 1000), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('JusticeMinistry') or dict(at=[-2064.1, 536.2, 84.3], turn=-5.5); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
