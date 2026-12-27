"""Pictures of the very long block with the salmon red balconies. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((14., -42., 2.2), (-20., -24., 9.), 74., (1500, 1000), SUN), 'corner': E((76., -44., 2.2), (36., -22., 14.), 66., (1400, 1100), SUN), 'long': E((-20., -160., 42.), (-28., -20., 18.), 62., (1700, 900), SUN), 'back': E((-60., 110., 75.), (-12., 0., 14.), 62., (1600, 1000), ((-.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('SalmonRow') or dict(at=[1386.2, 2500.6, -4.2], turn=312.4); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
