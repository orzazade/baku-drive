"""Pictures of the railways office; `left` and `right` stand where the photographers of the two pictures on Wikimapia stood (solved, README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48] [trees=<Trees.glb>]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; GAME = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75); EVENING = ((-.72, -.62, 13.), 11, (1, .72, .42), -1.75); NOON = ((-.80, -.50, 30.), 12, (1, .95, .88), -1.75)
V = {'right': ((63.38, -83.84, 1.65, -.565, .114, .001, 1016.8), (1024, 768), (0, 0, 1024, 768), EVENING), 'left': ((-71.02, -75.66, 2.85, .652, -.011, -.034, 521.5*2), (1200, 1012), (0, 0, 1200, 604), NOON),
     'street': E((-20., -62., 1.3), (0., -18., 9.), 74., (1500, 1000), GAME), 'arch': E((-8., -33., 1.7), (0., -14., 9.), 78., (1400, 1300), GAME), 'top': E((-9., -40., 16.), (-3., -18., 24.), 60., (1500, 1000), GAME), 'wing': E((58., -44., 1.4), (40., -10., 9.), 66., (1400, 1100), GAME),
     'back': E((70., 85., 1.6), (10., 40., 8.), 70., (1400, 900), GAME), 'above': E((-50., -110., 85.), (0., 8., 6.), 56., (1500, 1100), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['RailwaysOffice']; surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
