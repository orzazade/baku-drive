"""Pictures of the press house; `photo` stands where the large photograph was taken. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; GAME = ((-.70, -.62, 40.), 12, (1, .97, .93), -1.75); HIGH = ((-.45, -.75, 50.), 12, (1, .98, .95), -1.75)
V = {'photo': E((-62.4, -45.3, 1.35), (-30.3, -21.4, 9.35), 57.9, (1500, 1000), GAME), 'portico': E((-22., -24., 1.6), (-4., -9., 3.6), 74., (1500, 1000), GAME), 'wing': E((-50., 12., 1.5), (-28., 14., 11.), 72., (1300, 1100), GAME), 'right': E((-8., -48., 1.5), (14., -20., 10.), 62., (1400, 1000), GAME),
     'avenue': E((60., -48., 1.6), (24., -4., 10.), 62., (1500, 950), HIGH), 'above': E((-75., -75., 75.), (-2., 0., 4.), 40., (1500, 1000), GAME), 'columns': E((-22., -36., 9.), (-8., -6.7, 15.), 40., (1400, 1000), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['PressHouse']; surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
