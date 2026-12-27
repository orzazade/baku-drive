"""Pictures of the Green Bazaar; `photo` is about the spot of the photograph on livetheworld.com. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; GAME = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75); HIGH = ((-.45, -.75, 55.), 12, (1, .98, .95), -1.75)
V = {'photo': ((-23.5, -71.5, 2.8, .585, .092, 0., 740.), (960, 540), (0, 0, 960, 540), HIGH), 'street': E((-10., -66., 1.3), (8., -42., 5.), 78., (1500, 900), GAME), 'near': E((4., -57., 1.6), (9., -42., 4.6), 76., (1500, 1000), GAME), 'door': E((22., -52., 1.6), (26., -42., 3.), 70., (1400, 1000), GAME),
     'side': E((75., -62., 1.5), (47., 0., 4.), 60., (1500, 900), GAME), 'back': E((70., 90., 1.6), (20., 62., 5.), 66., (1500, 900), GAME), 'above': E((-40., -120., 70.), (5., 8., 3.), 56., (1500, 1000), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['GreenBazaar']; surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
