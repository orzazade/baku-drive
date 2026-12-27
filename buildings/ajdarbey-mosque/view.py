"""Pictures of the Ajdarbey Mosque; `southwest` and `northwest` stand where two of the photographs were taken. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; GAME = ((.62, -.70, 33.), 12, (1, .97, .93), -1.75); HIGH = ((.45, -.75, 50.), 12, (1, .98, .95), -1.75)
V = {'southwest': E((55.7, -28.4, 2.7), (16.5, -8., 11.0), 48., (1280, 1146), GAME), 'northwest': E((-35.5, -62.5, 1.6), (8., -11.5, 9.0), 30., (1280, 1117), GAME), 'wall': E((33., -25., 1.6), (28., -14., 2.6), 70., (1500, 900), GAME), 'portal': E((-14., -42., 1.6), (-6., -28., 3.4), 60., (1300, 1000), GAME),
     'balcony': E((36., -26., 14.), (19.5, -2.2, 21.8), 26., (1000, 1100), GAME), 'ring': E((-10., -45., 16.), (10.6, -11.2, 15.), 26., (1400, 1100), GAME), 'above': E((60., -70., 62.), (4., -4., 3.), 42., (1500, 1100), HIGH), 'back': E((62., 50., 12.), (6., 0., 7.), 50., (1500, 950), HIGH)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['AjdarbeyMosque']; surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
